import typer
import asyncio
from typing import Optional
from app.db import AsyncSessionLocal
from app.services.auth import AuthService
from app.tasks.sample import test_celery_plumbing

app = typer.Typer(help="Youtube Analyzer Management CLI")

@app.command()
def login_writer():
    """
    Authenticate the Writer account (Google Sheets owner).
    """
    async def _run():
        async with AsyncSessionLocal() as session:
            auth = AuthService(session)
            await auth.login_flow("writer")

    asyncio.run(_run())

@app.command()
def login_channel():
    """
    Authenticate a Channel account (YouTube Analytics reader).
    """
    async def _run():
        async with AsyncSessionLocal() as session:
            auth = AuthService(session)
            await auth.login_flow("channel")

    asyncio.run(_run())

@app.command()
def init_db():
    """
    Initialize database (run migrations).
    """
    import subprocess
    print("Running database migrations...")
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        print("Database initialized successfully.")
    except subprocess.CalledProcessError as e:
        print(f"Error running migrations: {e}")
        raise typer.Exit(code=1)

@app.command()
def trigger_test_task(message: str = "Manual Trigger"):
    """
    Trigger the sample Celery task to verify worker connectivity.
    """
    print(f"Sending task with message: {message}")
    task_result = test_celery_plumbing.delay(message=message)
    print(f"Task sent! ID: {task_result.id}")

if __name__ == "__main__":
    app()
