import json
import logging
from typing import Optional

from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.models import GoogleIdentity
from app.security import encrypt_token

logger = logging.getLogger(__name__)

# Scopes based on user requirements + email for identification
SCOPES_WRITER = [
    "https://www.googleapis.com/auth/drive.file",
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/userinfo.email"
]

SCOPES_CHANNEL = [
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
    "https://www.googleapis.com/auth/yt-analytics-monetary.readonly",
    "https://www.googleapis.com/auth/userinfo.email"
]

class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def login_flow(self, identity_type: str) -> None:
        """
        Executes the OOB (Copy-Paste) OAuth flow.
        Prints the URL to stdout and waits for the code.
        """
        if identity_type == "writer":
            client_secrets_path = settings.GOOGLE_WRITER_CLIENT_SECRET_PATH
            scopes = SCOPES_WRITER
        elif identity_type == "channel":
            client_secrets_path = settings.GOOGLE_CHANNEL_CLIENT_SECRET_PATH
            scopes = SCOPES_CHANNEL
        else:
            raise ValueError("Invalid identity_type. Must be 'writer' or 'channel'.")

        # Create the flow using the client secrets file
        try:
            flow = InstalledAppFlow.from_client_secrets_file(
                client_secrets_path, scopes=scopes
            )
        except FileNotFoundError:
            print(f"Error: Client secrets file not found at {client_secrets_path}")
            return

        # The OOB flow
        flow.redirect_uri = "urn:ietf:wg:oauth:2.0:oob"

        auth_url, _ = flow.authorization_url(prompt="consent")

        print("Please visit this URL to authorize this application:")
        print(f"\n{auth_url}\n")

        code = input("Enter the authorization code: ").strip()

        try:
            flow.fetch_token(code=code)
        except Exception as e:
            print(f"Failed to fetch token: {e}")
            return

        creds = flow.credentials

        if not creds.refresh_token:
            print("Error: No refresh token returned. Revoke access and try again.")
            return

        # Fetch user email to identify the record
        try:
            email = self._get_user_email(creds)
            print(f"Authenticated as: {email}")
        except Exception as e:
            print(f"Failed to retrieve user email: {e}")
            return

        # Save to DB
        await self.save_credentials(creds, identity_type, email)

    def _get_user_email(self, creds: Credentials) -> str:
        """Helper to fetch email from Google UserInfo API"""
        service = build('oauth2', 'v2', credentials=creds)
        user_info = service.userinfo().get().execute()
        return user_info['email']

    async def save_credentials(self, creds: Credentials, identity_type: str, email: str) -> None:
        """
        Saves or updates the credentials in the database.
        """
        # Encrypt the refresh token
        encrypted_token = encrypt_token(creds.refresh_token)

        # Check if exists
        stmt = select(GoogleIdentity).where(GoogleIdentity.email == email)
        result = await self.session.execute(stmt)
        identity = result.scalar_one_or_none()

        if identity:
            identity.token_blob = encrypted_token
            identity.identity_type = identity_type
            print(f"Updated credentials for {email}")
        else:
            identity = GoogleIdentity(
                email=email,
                token_blob=encrypted_token,
                identity_type=identity_type
            )
            self.session.add(identity)
            print(f"Created new identity for {email}")

        await self.session.commit()
