import os
os.environ['DATABASE_URL'] = 'postgresql+psycopg://user:pass@localhost/db'
os.environ['REDIS_URL'] = 'redis://localhost:6379/0'
os.environ['TOKEN_ENCRYPTION_KEY'] = 'dummy'

try:
    from app.worker import celery_app
    print(f"Celery app loaded: {celery_app.main}")
except Exception as e:
    print(f"Failed to load Celery app: {e}")
    exit(1)
