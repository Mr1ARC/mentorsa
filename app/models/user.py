from datetime import datetime, timedelta
from typing import Dict, List, Optional
import bcrypt
import jwt
from app.core.config import settings
from firebase_admin import firestore
from app.core.firebase import db
from app.services.database import with_cache, clear_cache, batch_get, batch_write, execute_query

# Get collection name from config
USERS_COLLECTION = settings.COLLECTIONS["users"]

class UserModel:
    def __init__(self):
        self.collection = USERS_COLLECTION
    
    async def hash_password(self, password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    async def verify_password(self, password: str, hashed: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    
    async def generate_token(self, user_id: str) -> str:
        """Generate JWT token for user"""
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {
            'user_id': user_id,
            'exp': expire.timestamp()
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    async def verify_token(self, token: str) -> Optional[str]:
        """Verify JWT token and return user_id"""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            return payload['user_id']
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    async def create_user(self, user_data: Dict) -> Dict:
        """Create a new user"""
        try:
            # Check if user already exists
            existing_user = await self.get_user_by_email(user_data['email'])
            if existing_user:
                return {'error': 'User with this email already exists'}
            
            # Hash password
            user_data['password'] = await self.hash_password(user_data['password'])
            
            # Add created_at timestamp
            user_data['created_at'] = firestore.SERVER_TIMESTAMP
            
            # Create user in Firestore
            user_ref = db.collection(self.collection).document()
            user_id = user_ref.id
            user_data['id'] = user_id
            
            await user_ref.set(user_data)
            
            # Generate token
            token = await self.generate_token(user_id)
            
            return {
                'id': user_id,
                'token': token,
                'name': user_data['name'],
                'email': user_data['email'],
                'username': user_data['username']
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    async def authenticate_user(self, email: str, password: str) -> Dict:
        """Authenticate user with email and password"""
        try:
            user = await self.get_user_by_email(email)
            
            if not user:
                return {'error': 'Invalid email or password'}
            
            if not await self.verify_password(password, user['password']):
                return {'error': 'Invalid email or password'}
            
            token = await self.generate_token(user['id'])
            
            return {
                'id': user['id'],
                'token': token,
                'name': user['name'],
                'email': user['email'],
                'username': user['username']
            }
            
        except Exception as e:
            return {'error': str(e)}
    
    @with_cache(USERS_COLLECTION, "id")
    async def get_user_by_id(self, user_id: str) -> Optional[Dict]:
        """Get user by ID with caching"""
        try:
            user_doc = await db.collection(self.collection).document(user_id).get()
            if user_doc.exists:
                user_data = user_doc.to_dict()
                user_data['id'] = user_doc.id
                return user_data
            return None
        except Exception:
            return None
    
    @with_cache(USERS_COLLECTION, "email")
    async def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user by email with caching"""
        try:
            users = await db.collection(self.collection).where('email', '==', email).limit(1).get()
            for user in users:
                user_data = user.to_dict()
                user_data['id'] = user.id
                return user_data
            return None
        except Exception:
            return None