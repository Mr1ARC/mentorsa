# MentorSA API Documentation

## Overview

This document provides comprehensive details about the MentorSA API for frontend developers. The API is built with FastAPI and provides endpoints for user management, messaging, notifications, posts, and mentorships.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

The API uses JWT (JSON Web Token) for authentication. To access protected endpoints, include the JWT token in the Authorization header:

```
Authorization: Bearer {token}
```

### Getting a Token

To get a token, use the login endpoint:

```
POST /users/login
```

## API Endpoints

### User Management

#### Register a new user

```
POST /users/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword",
  "name": "User Name",
  "bio": "User bio",
  "profile_picture": "url_to_profile_picture",
  "skills": ["Skill1", "Skill2"],
  "interests": ["Interest1", "Interest2"]
}
```

**Response:**
```json
{
  "id": "user_id",
  "email": "user@example.com",
  "name": "User Name",
  "token": "jwt_token"
}
```

#### Login

```
POST /users/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "securepassword"
}
```

**Response:**
```json
{
  "id": "user_id",
  "email": "user@example.com",
  "name": "User Name",
  "token": "jwt_token"
}
```

#### Get Current User Profile

```
GET /users/me
```

**Response:**
```json
{
  "id": "user_id",
  "email": "user@example.com",
  "name": "User Name",
  "bio": "User bio",
  "profile_picture": "url_to_profile_picture",
  "skills": ["Skill1", "Skill2"],
  "interests": ["Interest1", "Interest2"],
  "created_at": "timestamp"
}
```

### Messages

#### Send a Message

```
POST /messages/send
```

**Request Body:**
```json
{
  "receiver_id": "receiver_user_id",
  "content": "Message content"
}
```

**Response:**
```json
{
  "id": "message_id",
  "sender_id": "sender_user_id",
  "receiver_id": "receiver_user_id",
  "content": "Message content",
  "created_at": "timestamp",
  "conversation_id": "conversation_id"
}
```

#### Get User Conversations

```
GET /messages/conversations
```

**Response:**
```json
[
  {
    "conversation_id": "conversation_id",
    "other_user": {
      "id": "user_id",
      "name": "User Name",
      "profile_picture": "url_to_profile_picture"
    },
    "last_message": {
      "content": "Last message content",
      "created_at": "timestamp",
      "sender_id": "sender_user_id"
    }
  }
]
```

#### Get Messages in a Conversation

```
GET /messages/{conversation_id}
```

**Response:**
```json
[
  {
    "id": "message_id",
    "sender_id": "sender_user_id",
    "receiver_id": "receiver_user_id",
    "content": "Message content",
    "created_at": "timestamp"
  }
]
```

### Notifications

#### Get User Notifications

```
GET /notifications
```

**Response:**
```json
[
  {
    "id": "notification_id",
    "user_id": "user_id",
    "content": "Notification content",
    "type": "notification_type",
    "read": false,
    "created_at": "timestamp",
    "related_id": "related_entity_id"
  }
]
```

#### Mark Notification as Read

```
PUT /notifications/{notification_id}/read
```

**Response:**
```json
{
  "success": true
}
```

### Posts

#### Create a Post

```
POST /posts
```

**Request Body:**
```json
{
  "content": "Post content",
  "image_url": "optional_image_url"
}
```

**Response:**
```json
{
  "id": "post_id",
  "user_id": "user_id",
  "content": "Post content",
  "image_url": "image_url",
  "likes": 0,
  "comments": [],
  "created_at": "timestamp"
}
```

#### Get All Posts

```
GET /posts
```

**Response:**
```json
[
  {
    "id": "post_id",
    "user_id": "user_id",
    "user": {
      "id": "user_id",
      "name": "User Name",
      "profile_picture": "url_to_profile_picture"
    },
    "content": "Post content",
    "image_url": "image_url",
    "likes": 0,
    "comments": [
      {
        "id": "comment_id",
        "user_id": "user_id",
        "user": {
          "id": "user_id",
          "name": "User Name",
          "profile_picture": "url_to_profile_picture"
        },
        "content": "Comment content",
        "created_at": "timestamp"
      }
    ],
    "created_at": "timestamp",
    "liked_by_user": false
  }
]
```

#### Like a Post

```
POST /posts/{post_id}/like
```

**Response:**
```json
{
  "success": true
}
```

#### Comment on a Post

```
POST /posts/{post_id}/comment
```

**Request Body:**
```json
{
  "content": "Comment content"
}
```

**Response:**
```json
{
  "id": "comment_id",
  "user_id": "user_id",
  "content": "Comment content",
  "created_at": "timestamp"
}
```

### Mentorships

#### Request Mentorship

```
POST /mentorships/request
```

**Request Body:**
```json
{
  "mentor_id": "mentor_user_id",
  "message": "Request message"
}
```

**Response:**
```json
{
  "id": "mentorship_id",
  "mentee_id": "mentee_user_id",
  "mentor_id": "mentor_user_id",
  "status": "pending",
  "message": "Request message",
  "created_at": "timestamp"
}
```

#### Get Available Mentors

```
GET /mentorships/mentors
```

**Response:**
```json
[
  {
    "id": "user_id",
    "name": "Mentor Name",
    "bio": "Mentor bio",
    "profile_picture": "url_to_profile_picture",
    "skills": ["Skill1", "Skill2"],
    "interests": ["Interest1", "Interest2"]
  }
]
```

#### Get Mentorship Requests (as Mentor)

```
GET /mentorships/requests/mentor
```

**Response:**
```json
[
  {
    "id": "mentorship_id",
    "mentee": {
      "id": "mentee_user_id",
      "name": "Mentee Name",
      "profile_picture": "url_to_profile_picture"
    },
    "status": "pending",
    "message": "Request message",
    "created_at": "timestamp"
  }
]
```

#### Get Mentorship Requests (as Mentee)

```
GET /mentorships/requests/mentee
```

**Response:**
```json
[
  {
    "id": "mentorship_id",
    "mentor": {
      "id": "mentor_user_id",
      "name": "Mentor Name",
      "profile_picture": "url_to_profile_picture"
    },
    "status": "pending",
    "message": "Request message",
    "created_at": "timestamp"
  }
]
```

#### Accept/Reject Mentorship Request

```
PUT /mentorships/{mentorship_id}/status
```

**Request Body:**
```json
{
  "status": "accepted" // or "rejected"
}
```

**Response:**
```json
{
  "success": true
}
```

## WebSocket API

The API also provides WebSocket endpoints for real-time communication.

### Connection

Connect to the WebSocket endpoint:

```
ws://localhost:8000/ws/{token}
```

Where `{token}` is your JWT token.

### Message Format

Messages sent and received through the WebSocket should follow this format:

```json
{
  "type": "chat",
  "data": {
    "receiver_id": "receiver_user_id",
    "content": "Message content"
  }
}
```

### Message Types

- `chat`: For direct messages between users
- `notification`: For system notifications
- `broadcast`: For broadcasting messages to all connected users

## Configuration

All API configuration is stored in `config.json` at the root of the project. This includes:

- Application settings (name, API prefix, debug mode, host, port)
- Security settings (secret key, algorithm, token expiration)
- Firebase configuration
- CORS settings
- Database collection names

## Error Handling

The API returns appropriate HTTP status codes and error messages:

- `400 Bad Request`: Invalid input data
- `401 Unauthorized`: Missing or invalid authentication
- `403 Forbidden`: Insufficient permissions
- `404 Not Found`: Resource not found
- `500 Internal Server Error`: Server-side error

Error responses follow this format:

```json
{
  "detail": "Error message"
}
```

## Running the API

To run the API locally:

```bash
python run.py
```

The API will be available at `http://localhost:8000` and the interactive documentation at `http://localhost:8000/docs`.
