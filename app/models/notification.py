from typing import Dict, List, Any
from firebase_admin import firestore
from app.core.firebase import db

class NotificationModel:
    def __init__(self):
        self.collection = 'notifications'
    
    async def create_notification(self, user_id: str, title: str, body: str, type_: str, reference_id: str = None) -> Dict:
        """Create a new notification"""
        try:
            notification_data = {
                'user_id': user_id,
                'title': title,
                'body': body,
                'type': type_,
                'reference_id': reference_id,
                'read': False,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            notification_ref = db.collection(self.collection).document()
            notification_id = notification_ref.id
            notification_data['id'] = notification_id
            
            await notification_ref.set(notification_data)
            
            return notification_data
            
        except Exception as e:
            return {'error': str(e)}
    
    async def get_notifications(self, user_id: str) -> List[Dict]:
        """Get all notifications for a user"""
        try:
            notifications = await db.collection(self.collection).where(
                'user_id', '==', user_id
            ).order_by('created_at', direction=firestore.Query.DESCENDING).get()
            
            result = []
            for notif in notifications:
                notif_data = notif.to_dict()
                notif_data['id'] = notif.id
                result.append(notif_data)
            
            return result
            
        except Exception as e:
            return []
    
    async def mark_as_read(self, notification_id: str, user_id: str) -> Dict:
        """Mark a notification as read"""
        try:
            notification_doc = await db.collection(self.collection).document(notification_id).get()
            
            if not notification_doc.exists:
                return {'error': 'Notification not found'}
            
            notification_data = notification_doc.to_dict()
            
            if notification_data.get('user_id') != user_id:
                return {'error': 'Unauthorized'}
            
            await db.collection(self.collection).document(notification_id).update({'read': True})
            
            return {'success': True}
            
        except Exception as e:
            return {'error': str(e)}