from typing import Dict, List, Any
from firebase_admin import firestore
from app.core.firebase import db
from app.models.notification import NotificationModel

notification_model = NotificationModel()

class MentorshipModel:
    def __init__(self):
        self.collection = 'mentorship_requests'
    
    async def request_mentorship(self, mentee_id: str, mentor_id: str, message: str) -> Dict:
        """Request mentorship from a mentor"""
        try:
            # Check if request already exists
            existing_requests = await db.collection(self.collection).where(
                'mentee_id', '==', mentee_id
            ).where(
                'mentor_id', '==', mentor_id
            ).where(
                'status', 'in', ['pending', 'accepted']
            ).get()
            
            if len(existing_requests) > 0:
                return {'error': 'Mentorship request already exists'}
            
            # Create request
            request_data = {
                'mentee_id': mentee_id,
                'mentor_id': mentor_id,
                'message': message,
                'status': 'pending',
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            request_ref = db.collection(self.collection).document()
            request_id = request_ref.id
            request_data['id'] = request_id
            
            await request_ref.set(request_data)
            
            # Create notification for mentor
            user_doc = await db.collection('users').document(mentee_id).get()
            if user_doc.exists:
                user_data = user_doc.to_dict()
                user_name = user_data.get('name', 'Someone')
                
                await notification_model.create_notification(
                    user_id=mentor_id,
                    title="New Mentorship Request",
                    body=f"{user_name} has requested you to be their mentor",
                    type_="mentorship_request",
                    reference_id=request_id
                )
            
            return request_data
            
        except Exception as e:
            return {'error': str(e)}
    
    async def get_mentors(self) -> List[Dict]:
        """Get all available mentors"""
        try:
            users = await db.collection('users').where('is_mentor', '==', True).get()
            
            result = []
            for user in users:
                user_data = user.to_dict()
                user_data['id'] = user.id
                
                # Remove sensitive information
                if 'password' in user_data:
                    del user_data['password']
                
                result.append(user_data)
            
            return result
            
        except Exception as e:
            return []
    
    async def get_mentorship_requests(self, user_id: str) -> List[Dict]:
        """Get all mentorship requests for a user"""
        try:
            # Get requests where user is mentor
            mentor_requests = await db.collection(self.collection).where(
                'mentor_id', '==', user_id
            ).order_by('created_at', direction=firestore.Query.DESCENDING).get()
            
            # Get requests where user is mentee
            mentee_requests = await db.collection(self.collection).where(
                'mentee_id', '==', user_id
            ).order_by('created_at', direction=firestore.Query.DESCENDING).get()
            
            result = []
            
            # Process mentor requests
            for req in mentor_requests:
                req_data = req.to_dict()
                req_data['id'] = req.id
                req_data['role'] = 'mentor'
                
                # Get mentee data
                mentee_id = req_data.get('mentee_id')
                if mentee_id:
                    user_doc = await db.collection('users').document(mentee_id).get()
                    if user_doc.exists:
                        user_data = user_doc.to_dict()
                        req_data['mentee'] = {
                            'id': mentee_id,
                            'name': user_data.get('name', ''),
                            'username': user_data.get('username', ''),
                            'profile_image': user_data.get('profile_image', '')
                        }
                
                result.append(req_data)
            
            # Process mentee requests
            for req in mentee_requests:
                req_data = req.to_dict()
                req_data['id'] = req.id
                req_data['role'] = 'mentee'
                
                # Get mentor data
                mentor_id = req_data.get('mentor_id')
                if mentor_id:
                    user_doc = await db.collection('users').document(mentor_id).get()
                    if user_doc.exists:
                        user_data = user_doc.to_dict()
                        req_data['mentor'] = {
                            'id': mentor_id,
                            'name': user_data.get('name', ''),
                            'username': user_data.get('username', ''),
                            'profile_image': user_data.get('profile_image', '')
                        }
                
                result.append(req_data)
            
            return result
            
        except Exception as e:
            return []
    
    async def update_mentorship_status(self, request_id: str, user_id: str, status: str) -> Dict:
        """Update mentorship request status"""
        try:
            request_doc = await db.collection(self.collection).document(request_id).get()
            
            if not request_doc.exists:
                return {'error': 'Mentorship request not found'}
            
            request_data = request_doc.to_dict()
            
            # Verify user is the mentor
            if request_data.get('mentor_id') != user_id:
                return {'error': 'Unauthorized'}
            
            # Update status
            await db.collection(self.collection).document(request_id).update({'status': status})
            
            # Create notification for mentee
            mentee_id = request_data.get('mentee_id')
            if mentee_id:
                user_doc = await db.collection('users').document(user_id).get()
                if user_doc.exists:
                    user_data = user_doc.to_dict()
                    user_name = user_data.get('name', 'Your mentor')
                    
                    if status == 'accepted':
                        await notification_model.create_notification(
                            user_id=mentee_id,
                            title="Mentorship Request Accepted",
                            body=f"{user_name} has accepted your mentorship request",
                            type_="mentorship_accepted",
                            reference_id=request_id
                        )
                    else:
                        await notification_model.create_notification(
                            user_id=mentee_id,
                            title="Mentorship Request Rejected",
                            body=f"{user_name} has rejected your mentorship request",
                            type_="mentorship_rejected",
                            reference_id=request_id
                        )
            
            return {'success': True}
            
        except Exception as e:
            return {'error': str(e)}