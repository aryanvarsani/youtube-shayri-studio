import os
import argparse
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
import config
import logging
import random

logger = logging.getLogger(__name__)

SCOPES = ['https://www.googleapis.com/auth/youtube.upload']

class YouTubeUploader:
    def __init__(self):
        self.client_secrets_file = config.CLIENT_SECRET_FILE
        self.credentials = None
        self.youtube = None

    def _get_authenticated_service(self):
        credentials_file = "token.json"
        
        if os.path.exists(credentials_file):
            self.credentials = Credentials.from_authorized_user_file(credentials_file, SCOPES)
            
        if not self.credentials or not self.credentials.valid:
            if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                self.credentials.refresh(Request())
            else:
                # Try both common naming conventions
                secret_file = self.client_secrets_file
                if not os.path.exists(secret_file):
                    if os.path.exists("client_secrets.json"):
                        secret_file = "client_secrets.json"
                    else:
                        logger.error(f"Neither {self.client_secrets_file} nor client_secrets.json found.")
                        return None
                    
                flow = InstalledAppFlow.from_client_secrets_file(secret_file, SCOPES)
                
                # Manual URL instructions for the user in the terminal
                print("\n" + "="*60)
                print("🔑 YOUTUBE AUTHENTICATION REQUIRED")
                print("If a browser window does not open automatically, please")
                print("COPY and PASTE the following URL into your web browser:")
                print("="*60 + "\n")
                
                self.credentials = flow.run_local_server(port=0)
                
            with open(credentials_file, 'w') as f:
                f.write(self.credentials.to_json())
                
        return build('youtube', 'v3', credentials=self.credentials)

    def authenticate(self):
        """Public method to trigger the OAuth flow."""
        return self._get_authenticated_service() is not None

    def upload(self, video_path: str, title: str, description: str, tags: list, privacy_status: str = "public", publish_at: str = None):
        """
        Uploads an MP4 file to YouTube as a Short with provided metadata.
        Optionally schedules the video for a future time.
        """
        logger.info(f"Starting YouTube upload for {video_path}")
        self.youtube = self._get_authenticated_service()
        
        if not self.youtube:
            logger.error("Failed to authenticate YouTube service.")
            return False

        body = {
            'snippet': {
                'title': title,
                'description': description,
                'tags': tags,
                'categoryId': '22' # People & Blogs
            },
            'status': {
                'privacyStatus': privacy_status, # "private", "public", "unlisted"
                'selfDeclaredMadeForKids': False
            }
        }

        if publish_at:
            logger.info(f"Scheduling video for: {publish_at}")
            body['status']['publishAt'] = publish_at
            # publishAt requires privacyStatus to be 'private'
            body['status']['privacyStatus'] = 'private'

        media_file = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype='video/mp4')
        
        try:
            request = self.youtube.videos().insert(
                part=','.join(body.keys()),
                body=body,
                media_body=media_file
            )
            
            response = None
            while response is None:
                status, response = request.next_chunk()
                if status:
                    logger.info(f"Uploaded {int(status.progress() * 100)}%")
                    
            logger.info(f"Upload complete. Video ID: {response['id']}")
            return True
            
        except Exception as e:
            logger.error(f"Error uploading video: {e}")
            return False

if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    uploader = YouTubeUploader()
    # Test call (requires client_secrets.json and interactive auth)
    # uploader.upload("output_videos/sample.mp4", "तेरी याद बहुत आती है...", "private")
