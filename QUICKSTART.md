# Quick Start Guide - NotifyHub

Get up and running in 5 minutes!

## Prerequisites

Make sure you have installed:
- Python 3.11 or higher
- Docker & Docker Compose (easiest way to run PostgreSQL and Redis)

## Step-by-Step Setup

### 1. Navigate to Project
```bash
cd notifyhub
```

### 2. Create Virtual Environment
```bash
python -m venv venv

# Activate it:
# On macOS/Linux:
source venv/bin/activate

# On Windows:
venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables
```bash
# Copy the example env file
cp .env.example .env

# Generate a secure secret key (optional but recommended)
python -c "import secrets; print(secrets.token_urlsafe(32))"

# Edit .env and replace SECRET_KEY with the generated value
# For Gmail, you'll need an "App Password" - see: https://support.google.com/accounts/answer/185833
```

### 5. Start Database Services
```bash
# Start PostgreSQL and Redis using Docker
docker-compose up -d postgres redis

# Verify they're running:
docker-compose ps
```

### 6. Run Database Migrations
```bash
# Create the database tables
alembic upgrade head
```

### 7. Start the FastAPI Application
```bash
# In one terminal window:
uvicorn app.main:app --reload

# You should see:
# INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 8. Start Celery Worker (Optional - for emails)
```bash
# In a SECOND terminal window (activate venv first):
source venv/bin/activate  # or venv\Scripts\activate on Windows
celery -A app.core.celery worker --loglevel=info
```

## Test It Out!

### 1. Open API Docs
Visit: http://localhost:8000/docs

### 2. Register a User
```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "demo@example.com",
    "username": "demouser",
    "password": "password123"
  }'
```

### 3. Login
```bash
curl -X POST "http://localhost:8000/auth/login?email=demo@example.com&password=password123"

# Copy the "access_token" from the response
```

### 4. Test WebSocket Connection (JavaScript)
Open your browser console and run:

```javascript
const token = "YOUR_ACCESS_TOKEN_HERE";
const ws = new WebSocket(`ws://localhost:8000/ws?token=${token}`);

ws.onopen = () => console.log("✅ Connected!");
ws.onmessage = (e) => console.log("📨 Message:", JSON.parse(e.data));
ws.onerror = (e) => console.error("❌ Error:", e);
```

### 5. Send a Test Notification
In the API docs (http://localhost:8000/docs):
1. Click on "Authorize" and enter: `Bearer YOUR_ACCESS_TOKEN`
2. Go to POST `/notifications/send`
3. Send:
```json
{
  "user_id": 1,
  "title": "Test Notification",
  "message": "Hello from NotifyHub!",
  "type": "info",
  "channel": "in_app"
}
```

You should see it arrive in your WebSocket connection immediately!

## Common Issues

### "Connection refused" errors
- Make sure Docker containers are running: `docker-compose ps`
- Start them: `docker-compose up -d postgres redis`

### "Module not found" errors
- Make sure virtual environment is activated
- Reinstall: `pip install -r requirements.txt`

### WebSocket won't connect
- Check your JWT token is valid (they expire in 30 mins by default)
- Make sure the server is running
- Try getting a new token by logging in again

### Alembic errors
- Drop and recreate: `alembic downgrade base && alembic upgrade head`
- Or reset the database: `docker-compose down -v && docker-compose up -d`

## Next Steps

1. **Explore the API**: Visit http://localhost:8000/docs
2. **Read the README**: Check out README.md for more details
3. **Try Extensions**: Pick a feature from the "Next Steps for Practice" section
4. **Write Tests**: Add more tests in `tests/test_api.py`

## Shutting Down

```bash
# Stop the FastAPI server: Ctrl+C in the terminal
# Stop Celery worker: Ctrl+C in the terminal
# Stop Docker services:
docker-compose down

# To remove all data (start fresh):
docker-compose down -v
```

## Quick Commands Reference

```bash
# Start everything
docker-compose up -d postgres redis
uvicorn app.main:app --reload

# Run migrations
alembic upgrade head

# Create new migration
alembic revision --autogenerate -m "description"

# Run tests
pytest

# Check code style
black app/ --check
flake8 app/

# Start Celery
celery -A app.core.celery worker --loglevel=info

# View logs
docker-compose logs -f postgres
docker-compose logs -f redis
```

Happy coding! 🚀
