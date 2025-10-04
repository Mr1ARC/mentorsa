import firebase_admin
from firebase_admin import credentials, firestore
import os
import json
from app.core.config import settings
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Firebase with error handling
db = None
firebase_app = None

try:
    # Check if we have environment variables for Firebase credentials
    if os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'):
        # Use credentials from file
        firebase_app = firebase_admin.initialize_app()
        logger.info("Firebase initialized using GOOGLE_APPLICATION_CREDENTIALS")
    else:
        # Create a properly formatted credential dictionary
        cred_dict = {
            "type": "service_account",
            "project_id": settings.FIREBASE_PROJECT_ID,
            "private_key_id": settings.FIREBASE_PRIVATE_KEY_ID,
            "private_key": settings.FIREBASE_PRIVATE_KEY.replace('\\n', '\n'),
            "client_email": settings.FIREBASE_CLIENT_EMAIL,
            "client_id": settings.FIREBASE_CLIENT_ID,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
            "client_x509_cert_url": settings.FIREBASE_CLIENT_CERT_URL
        }
        
        # Validate the private key format
        if not cred_dict["private_key"].startswith("-----BEGIN PRIVATE KEY-----"):
            logger.warning("Private key doesn't have the correct format. Using mock implementation for development.")
            # For development, you can use a mock implementation
            from unittest.mock import MagicMock
            db = MagicMock()
            # Set up basic mock functionality
            db.collection.return_value.document.return_value.get.return_value.exists = False
            db.collection.return_value.document.return_value.get.return_value.to_dict.return_value = {}
        else:
            # Initialize Firebase with the credentials
            cred = credentials.Certificate(cred_dict)
            firebase_app = firebase_admin.initialize_app(cred)
            db = firestore.client()
            logger.info("Firebase initialized successfully with provided credentials")
            
except Exception as e:
    logger.error(f"Error initializing Firebase: {str(e)}")
    # For development, provide a mock implementation
    from unittest.mock import MagicMock
    db = MagicMock()
    # Set up basic mock functionality
    db.collection.return_value.document.return_value.get.return_value.exists = False
    db.collection.return_value.document.return_value.get.return_value.to_dict.return_value = {}