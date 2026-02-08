# NotifyHub - Real-time Notification System

A production-ready backend practice project built with FastAPI, featuring real-time notifications via WebSockets, multi-channel delivery (in-app, email), and scalable architecture using Redis pub/sub.

## Features

- 🔐 **JWT Authentication** - Secure user registration and login
- 🔄 **Real-time WebSocket Notifications** - Instant delivery to connected clients
- 📧 **Multi-channel Delivery** - In-app, email, or both
- 🎯 **User Preferences** - Customizable notification settings
- 📊 **Notification History** - Persistent storage with read/unread tracking
- 🚀 **Scalable Architecture** - Redis pub/sub for horizontal scaling
- 📨 **Background Tasks** - Celery for async email sending
- 🔧 **Admin Features** - Broadcast notifications to users or groups

## Tech Stack

- **FastAPI** - Modern, fast web framework
- **PostgreSQL** - Primary database
- **Redis** - Pub/sub and caching
- **SQLAlchemy** - ORM with async support
- **Celery** - Distributed task queue
- **Alembic** - Database migrations
- **WebSockets** - Real-time bidirectional communication

## Project Structure

```
notifyhub/
├── app/
│   ├── api/              # API routes
│   │   ├── auth.py       # Authentication endpoints
│   │   ├── notifications.py
│   │   ├── preferences.py
│   │   ├── schemas.py    # Pydantic models
│   │   └── dependencies.py
│   ├── core/             # Core configuration
│   │   ├── config.py     # Settings
│   │   ├── database.py   # DB setup
│   │   ├── security.py   # Auth utilities
│   │   ├── redis.py      # Redis client
│   │   └── celery.py     # Celery config
│   ├── models/           # SQLAlchemy models
│   │   ├── user.py
│   │   ├── notification.py
│   │   └── preference.py
│   ├── services/         # Business logic
│   │   ├── notification_service.py
│   │   └── email.py      # Celery tasks
│   ├── websockets/       # WebSocket handlers
│   │   ├── manager.py    # Connection manager
│   │   └── endpoints.py  # WS routes
│   └── main.py           # FastAPI app
├── alembic/              # Database migrations
├── tests/                # Test files
├── requirements.txt
├── docker-compose.yml
├── Dockerfile
└── .env.example
```

## Getting Started

### Prerequisites

- Python 3.11+
- PostgreSQL 14+
- Redis 7+
- (Optional) Docker & Docker Compose

### Installation

1. **Clone or download the project:**
   ```bash
   cd notifyhub
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start database services (with Docker):**
   ```bash
   docker-compose up -d postgres redis
   ```

   Or install PostgreSQL and Redis locally.

6. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

7. **Start the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

8. **Start Celery worker (in separate terminal):**
   ```bash
   celery -A app.core.celery worker --loglevel=info
   ```

The API will be available at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

## API Endpoints

### Authentication
- `POST /auth/register` - Register new user
- `POST /auth/login` - Login and get JWT token

### Notifications
- `GET /notifications` - Get user's notifications (paginated)
- `GET /notifications/{id}` - Get specific notification
- `PATCH /notifications/{id}/read` - Mark as read
- `DELETE /notifications/{id}` - Delete notification
- `POST /notifications/send` - Send notification (admin)
- `POST /notifications/broadcast` - Broadcast to users (admin)

### Preferences
- `GET /preferences` - Get user preferences
- `PUT /preferences` - Update preferences

### WebSocket
- `WS /ws?token={jwt_token}` - WebSocket connection

## WebSocket Usage

### Connect to WebSocket
```javascript
const token = "your-jwt-token";
const ws = new WebSocket(`ws://localhost:8000/ws?token=${token}`);

ws.onopen = () => {
  console.log("Connected");
  
  // Send ping for keep-alive
  setInterval(() => {
    ws.send(JSON.stringify({ type: "ping" }));
  }, 30000);
};

ws.onmessage = (event) => {
  const data = JSON.parse(event.data);
  
  if (data.type === "notification") {
    console.log("New notification:", data.data);
    // Handle notification in UI
  }
};
```

## Development

### Create Database Migration
```bash
alembic revision --autogenerate -m "description"
alembic upgrade head
```

### Run Tests
```bash
pytest
```

### Code Formatting
```bash
black app/
flake8 app/
```

## Docker Deployment

Build and run everything with Docker:
```bash
docker-compose up --build
```

## Environment Variables

See `.env.example` for all available configuration options.

Key variables:
- `DATABASE_URL` - PostgreSQL connection string
- `REDIS_URL` - Redis connection string
- `SECRET_KEY` - JWT secret key (change in production!)
- `MAIL_*` - Email configuration

## Next Steps for Practice

### Beginner Extensions
- [ ] Add pagination metadata to responses
- [ ] Implement notification filtering by type
- [ ] Add user profile endpoints
- [ ] Create simple notification templates

### Intermediate Extensions
- [ ] Add rate limiting with Redis
- [ ] Implement notification scheduling
- [ ] Add push notifications (FCM/APNS)
- [ ] Create admin dashboard endpoints
- [ ] Add notification statistics/analytics
- [ ] Implement notification categories/tags

### Advanced Extensions
- [ ] Add multi-tenancy support
- [ ] Implement notification templates with variables
- [ ] Add webhook delivery channel
- [ ] Create notification delivery rules engine
- [ ] Implement read receipts and delivery confirmations
- [ ] Add A/B testing for notifications
- [ ] Build notification priority queue
- [ ] Add GraphQL API layer

## Testing the System

1. Register a user via `/auth/register`
2. Login to get JWT token
3. Connect to WebSocket with token
4. Send a notification via `/notifications/send`
5. See it arrive in real-time on WebSocket
6. Check notification history via `/notifications`

## Troubleshooting

**WebSocket not connecting:**
- Ensure JWT token is valid
- Check Redis is running
- Verify firewall/CORS settings

**Emails not sending:**
- Check Celery worker is running
- Verify email credentials in .env
- Check Celery logs for errors

**Database errors:**
- Run migrations: `alembic upgrade head`
- Check PostgreSQL is running
- Verify DATABASE_URL in .env

## License

This is a practice project - feel free to use and modify as needed!

## Contributing

This is a learning project, but suggestions and improvements are welcome!
