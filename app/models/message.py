from typing import Dict, List, Any, Optional
from firebase_admin import firestore
from app.core.firebase import db
import uuid

class MessageModel:
    def __init__(self):
        self.collection = 'messages'
        self.conversations_collection = 'conversations'
    
    async def create_message(self, sender_id: str, receiver_id: str, content: str, message_type: str = "text") -> Dict:
        """Create a new message"""
        try:
            # Get or create conversation
            conversation_id = await self._get_or_create_conversation(sender_id, receiver_id)
            
            # Create message
            message_data = {
                'sender_id': sender_id,
                'receiver_id': receiver_id,
                'content': content,
                'message_type': message_type,
                'conversation_id': conversation_id,
                'read': False,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            message_ref = db.collection(self.collection).document()
            message_id = message_ref.id
            message_data['id'] = message_id
            
            await message_ref.set(message_data)
            
            # Update conversation with last message
            await db.collection(self.conversations_collection).document(conversation_id).update({
                'last_message': content,
                'last_message_time': firestore.SERVER_TIMESTAMP,
                'last_sender_id': sender_id
            })
            
            return message_data
            
        except Exception as e:
            return {'error': str(e)}
    
    async def _get_or_create_conversation(self, user1_id: str, user2_id: str) -> str:
        """Get or create a conversation between two users"""
        try:
            # Check if conversation exists
            conversations = await db.collection(self.conversations_collection).where(
                'participants', 'array_contains', user1_id
            ).get()
            
            for conv in conversations:
                conv_data = conv.to_dict()
                if user2_id in conv_data.get('participants', []):
                    return conv.id
            
            # Create new conversation
            conversation_data = {
                'participants': [user1_id, user2_id],
                'created_at': firestore.SERVER_TIMESTAMP,
                'last_message': '',
                'last_message_time': firestore.SERVER_TIMESTAMP,
                'last_sender_id': ''
            }
            
            conversation_ref = db.collection(self.conversations_collection).document()
            conversation_id = conversation_ref.id
            
            await conversation_ref.set(conversation_data)
            
            return conversation_id
            
        except Exception as e:
            raise Exception(f"Error getting or creating conversation: {str(e)}")
    
    async def get_conversations(self, user_id: str) -> List[Dict]:
        """Get all conversations for a user"""
        try:
            conversations = await db.collection(self.conversations_collection).where(
                'participants', 'array_contains', user_id
            ).order_by('last_message_time', direction=firestore.Query.DESCENDING).get()
            
            result = []
            for conv in conversations:
                conv_data = conv.to_dict()
                conv_data['id'] = conv.id
                
                # Get other participant
                other_participant_id = next((p for p in conv_data['participants'] if p != user_id), None)
                
                # Get other participant details
                if other_participant_id:
                    user_doc = await db.collection('users').document(other_participant_id).get()
                    if user_doc.exists:
                        user_data = user_doc.to_dict()
                        conv_data['other_participant'] = {
                            'id': other_participant_id,
                            'name': user_data.get('name', ''),
                            'username': user_data.get('username', ''),
                            'profile_image': user_data.get('profile_image', '')
                        }
                
                result.append(conv_data)
            
            return result
            
        except Exception as e:
            return []
    
    async def get_messages_by_conversation(self, conversation_id: str, user_id: str) -> List[Dict]:
        """Get all messages in a conversation"""
        try:
            # Verify user is part of conversation
            conv_doc = await db.collection(self.conversations_collection).document(conversation_id).get()
            if not conv_doc.exists:
                return []
            
            conv_data = conv_doc.to_dict()
            if user_id not in conv_data.get('participants', []):
                return []
            
            # Get messages
            messages = await db.collection(self.collection).where(
                'conversation_id', '==', conversation_id
            ).order_by('created_at').get()
            
            result = []
            for msg in messages:
                msg_data = msg.to_dict()
                msg_data['id'] = msg.id
                result.append(msg_data)
                
                # Mark as read if receiver is current user
                if msg_data.get('receiver_id') == user_id and not msg_data.get('read', False):
                    await db.collection(self.collection).document(msg.id).update({'read': True})
            
            return result
            
        except Exception as e:
            return []