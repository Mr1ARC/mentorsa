"""
Database service with connection pooling and caching for optimized Firestore operations.
"""
import functools
import time
from typing import Any, Callable, Dict, List, Optional, TypeVar, cast
import logging
from google.cloud.firestore_v1.base_query import BaseQuery
from app.core.firebase import db

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Type variables for function signatures
T = TypeVar('T')
R = TypeVar('R')

# In-memory cache for frequently accessed data
_cache: Dict[str, Dict[str, Any]] = {
    "data": {},
    "expiry": {}
}

# Default cache expiration time (in seconds)
DEFAULT_CACHE_EXPIRY = 300  # 5 minutes


def with_cache(
    collection: str,
    key_prefix: str,
    expiry: int = DEFAULT_CACHE_EXPIRY
) -> Callable[[Callable[..., R]], Callable[..., R]]:
    """
    Decorator to cache function results.
    
    Args:
        collection: The Firestore collection name
        key_prefix: Prefix for the cache key
        expiry: Cache expiry time in seconds
        
    Returns:
        Decorated function with caching
    """
    def decorator(func: Callable[..., R]) -> Callable[..., R]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> R:
            # Generate cache key from function arguments
            cache_key = f"{key_prefix}:{':'.join(str(arg) for arg in args if not callable(arg))}"
            if kwargs:
                cache_key += f":{':'.join(f'{k}={v}' for k, v in kwargs.items())}"
            
            # Check if result is in cache and not expired
            current_time = time.time()
            if (
                collection in _cache["data"] and
                cache_key in _cache["data"][collection] and
                _cache["expiry"][collection][cache_key] > current_time
            ):
                logger.debug(f"Cache hit for {cache_key}")
                return cast(R, _cache["data"][collection][cache_key])
            
            # Execute function and cache result
            result = await func(*args, **kwargs)
            
            # Initialize collection in cache if it doesn't exist
            if collection not in _cache["data"]:
                _cache["data"][collection] = {}
                _cache["expiry"][collection] = {}
            
            # Store result in cache with expiry time
            _cache["data"][collection][cache_key] = result
            _cache["expiry"][collection][cache_key] = current_time + expiry
            
            return result
        return wrapper
    return decorator


def clear_cache(collection: Optional[str] = None, key_prefix: Optional[str] = None) -> None:
    """
    Clear cache entries.
    
    Args:
        collection: Optional collection to clear
        key_prefix: Optional key prefix to clear
    """
    if collection is None:
        # Clear all cache
        _cache["data"].clear()
        _cache["expiry"].clear()
        logger.debug("Cleared all cache")
    elif key_prefix is None:
        # Clear collection cache
        if collection in _cache["data"]:
            _cache["data"][collection].clear()
            _cache["expiry"][collection].clear()
            logger.debug(f"Cleared cache for collection {collection}")
    else:
        # Clear specific keys with prefix
        if collection in _cache["data"]:
            keys_to_remove = [
                k for k in _cache["data"][collection].keys()
                if k.startswith(f"{key_prefix}:")
            ]
            for k in keys_to_remove:
                del _cache["data"][collection][k]
                del _cache["expiry"][collection][k]
            logger.debug(f"Cleared cache for {collection} with prefix {key_prefix}")


async def batch_get(
    collection: str,
    doc_ids: List[str]
) -> Dict[str, Dict[str, Any]]:
    """
    Efficiently get multiple documents in a single batch.
    
    Args:
        collection: Firestore collection name
        doc_ids: List of document IDs to retrieve
        
    Returns:
        Dictionary mapping document IDs to document data
    """
    if not doc_ids:
        return {}
    
    # Check cache first
    result = {}
    missing_ids = []
    
    if collection in _cache["data"]:
        current_time = time.time()
        for doc_id in doc_ids:
            cache_key = f"doc:{doc_id}"
            if (
                cache_key in _cache["data"][collection] and
                _cache["expiry"][collection][cache_key] > current_time
            ):
                result[doc_id] = _cache["data"][collection][cache_key]
            else:
                missing_ids.append(doc_id)
    else:
        missing_ids = doc_ids
        _cache["data"][collection] = {}
        _cache["expiry"][collection] = {}
    
    # Fetch missing documents
    if missing_ids:
        # Split into chunks of 10 (Firestore limit)
        chunk_size = 10
        for i in range(0, len(missing_ids), chunk_size):
            chunk = missing_ids[i:i + chunk_size]
            docs = []
            
            # Get document references
            doc_refs = [db.collection(collection).document(doc_id) for doc_id in chunk]
            
            # Get documents in batch
            docs = await db.get_all(doc_refs)
            
            # Process results
            for j, doc in enumerate(docs):
                doc_id = chunk[j]
                if doc.exists:
                    doc_data = doc.to_dict()
                    result[doc_id] = doc_data
                    
                    # Cache the result
                    cache_key = f"doc:{doc_id}"
                    _cache["data"][collection][cache_key] = doc_data
                    _cache["expiry"][collection][cache_key] = time.time() + DEFAULT_CACHE_EXPIRY
    
    return result


async def batch_write(
    collection: str,
    data: Dict[str, Dict[str, Any]]
) -> None:
    """
    Efficiently write multiple documents in a single batch.
    
    Args:
        collection: Firestore collection name
        data: Dictionary mapping document IDs to document data
    """
    if not data:
        return
    
    # Create a batch
    batch = db.batch()
    
    # Add write operations to batch
    for doc_id, doc_data in data.items():
        doc_ref = db.collection(collection).document(doc_id)
        batch.set(doc_ref, doc_data)
        
        # Update cache
        if collection not in _cache["data"]:
            _cache["data"][collection] = {}
            _cache["expiry"][collection] = {}
        
        cache_key = f"doc:{doc_id}"
        _cache["data"][collection][cache_key] = doc_data
        _cache["expiry"][collection][cache_key] = time.time() + DEFAULT_CACHE_EXPIRY
    
    # Commit the batch
    await batch.commit()
    logger.debug(f"Batch wrote {len(data)} documents to {collection}")


async def execute_query(query: BaseQuery) -> List[Dict[str, Any]]:
    """
    Execute a Firestore query with optimized performance.
    
    Args:
        query: Firestore query object
        
    Returns:
        List of document data
    """
    # Execute query
    docs = await query.get()
    
    # Process results
    results = []
    for doc in docs:
        if doc.exists:
            doc_data = doc.to_dict()
            doc_data["id"] = doc.id
            results.append(doc_data)
            
            # Cache individual document
            collection = query._parent.id
            if collection not in _cache["data"]:
                _cache["data"][collection] = {}
                _cache["expiry"][collection] = {}
            
            cache_key = f"doc:{doc.id}"
            _cache["data"][collection][cache_key] = doc_data
            _cache["expiry"][collection][cache_key] = time.time() + DEFAULT_CACHE_EXPIRY
    
    return results