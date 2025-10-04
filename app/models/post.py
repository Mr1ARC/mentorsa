from typing import Dict, List, Any
from firebase_admin import firestore
from app.core.firebase import db
from app.models.notification import NotificationModel

notification_model = NotificationModel()

class PostModel:
    def __init__(self):
        self.collection = 'posts'
        self.comments_collection = 'comments'
    
    async def create_post(self, user_id: str, content: str, post_type: str = "text") -> Dict:
        """Create a new post"""
        try:
            post_data = {
                'user_id': user_id,
                'content': content,
                'post_type': post_type,
                'likes': [],
                'like_count': 0,
                'comment_count': 0,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            post_ref = db.collection(self.collection).document()
            post_id = post_ref.id
            post_data['id'] = post_id
            
            await post_ref.set(post_data)
            
            # Get user data
            user_doc = await db.collection('users').document(user_id).get()
            if user_doc.exists:
                user_data = user_doc.to_dict()
                post_data['user'] = {
                    'id': user_id,
                    'name': user_data.get('name', ''),
                    'username': user_data.get('username', ''),
                    'profile_image': user_data.get('profile_image', '')
                }
            
            return post_data
            
        except Exception as e:
            return {'error': str(e)}
    
    async def get_posts(self) -> List[Dict]:
        """Get all posts"""
        try:
            posts = await db.collection(self.collection).order_by(
                'created_at', direction=firestore.Query.DESCENDING
            ).get()
            
            result = []
            for post in posts:
                post_data = post.to_dict()
                post_data['id'] = post.id
                
                # Get user data
                user_id = post_data.get('user_id')
                if user_id:
                    user_doc = await db.collection('users').document(user_id).get()
                    if user_doc.exists:
                        user_data = user_doc.to_dict()
                        post_data['user'] = {
                            'id': user_id,
                            'name': user_data.get('name', ''),
                            'username': user_data.get('username', ''),
                            'profile_image': user_data.get('profile_image', '')
                        }
                
                # Get comments
                comments = await db.collection(self.comments_collection).where(
                    'post_id', '==', post.id
                ).order_by('created_at').limit(3).get()
                
                post_data['comments'] = []
                for comment in comments:
                    comment_data = comment.to_dict()
                    comment_data['id'] = comment.id
                    
                    # Get comment user data
                    comment_user_id = comment_data.get('user_id')
                    if comment_user_id:
                        user_doc = await db.collection('users').document(comment_user_id).get()
                        if user_doc.exists:
                            user_data = user_doc.to_dict()
                            comment_data['user'] = {
                                'id': comment_user_id,
                                'name': user_data.get('name', ''),
                                'username': user_data.get('username', ''),
                                'profile_image': user_data.get('profile_image', '')
                            }
                    
                    post_data['comments'].append(comment_data)
                
                result.append(post_data)
            
            return result
            
        except Exception as e:
            return []
    
    async def like_post(self, post_id: str, user_id: str) -> Dict:
        """Like or unlike a post"""
        try:
            post_doc = await db.collection(self.collection).document(post_id).get()
            
            if not post_doc.exists:
                return {'error': 'Post not found'}
            
            post_data = post_doc.to_dict()
            likes = post_data.get('likes', [])
            
            if user_id in likes:
                # Unlike
                likes.remove(user_id)
                await db.collection(self.collection).document(post_id).update({
                    'likes': likes,
                    'like_count': len(likes)
                })
            else:
                # Like
                likes.append(user_id)
                await db.collection(self.collection).document(post_id).update({
                    'likes': likes,
                    'like_count': len(likes)
                })
                
                # Create notification for post owner
                post_owner_id = post_data.get('user_id')
                if post_owner_id and post_owner_id != user_id:
                    # Get user data
                    user_doc = await db.collection('users').document(user_id).get()
                    if user_doc.exists:
                        user_data = user_doc.to_dict()
                        user_name = user_data.get('name', 'Someone')
                        
                        await notification_model.create_notification(
                            user_id=post_owner_id,
                            title="New Like",
                            body=f"{user_name} liked your post",
                            type_="like",
                            reference_id=post_id
                        )
            
            return {'success': True}
            
        except Exception as e:
            return {'error': str(e)}
    
    async def add_comment(self, post_id: str, user_id: str, content: str) -> Dict:
        """Add a comment to a post"""
        try:
            post_doc = await db.collection(self.collection).document(post_id).get()
            
            if not post_doc.exists:
                return {'error': 'Post not found'}
            
            comment_data = {
                'post_id': post_id,
                'user_id': user_id,
                'content': content,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            
            comment_ref = db.collection(self.comments_collection).document()
            comment_id = comment_ref.id
            comment_data['id'] = comment_id
            
            await comment_ref.set(comment_data)
            
            # Update comment count
            post_data = post_doc.to_dict()
            comment_count = post_data.get('comment_count', 0) + 1
            await db.collection(self.collection).document(post_id).update({
                'comment_count': comment_count
            })
            
            # Get user data
            user_doc = await db.collection('users').document(user_id).get()
            if user_doc.exists:
                user_data = user_doc.to_dict()
                comment_data['user'] = {
                    'id': user_id,
                    'name': user_data.get('name', ''),
                    'username': user_data.get('username', ''),
                    'profile_image': user_data.get('profile_image', '')
                }
            
            # Create notification for post owner
            post_owner_id = post_data.get('user_id')
            if post_owner_id and post_owner_id != user_id:
                # Get user data
                user_name = comment_data.get('user', {}).get('name', 'Someone')
                
                await notification_model.create_notification(
                    user_id=post_owner_id,
                    title="New Comment",
                    body=f"{user_name} commented on your post",
                    type_="comment",
                    reference_id=post_id
                )
            
            return comment_data
            
        except Exception as e:
            return {'error': str(e)}