"""
Gmail API Connector
Handles Gmail OAuth authentication and email fetching
"""
import os
import base64
import pickle
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from email import message_from_bytes
import re

class GmailConnector:
    """Handles Gmail API operations"""
    
    def __init__(self, credentials_file='credentials.json', token_file='token.json', scopes=None):
        """
        Initialize Gmail connector
        
        Args:
            credentials_file: Path to OAuth credentials JSON
            token_file: Path to store/load OAuth token
            scopes: List of Gmail API scopes
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes or ['https://www.googleapis.com/auth/gmail.readonly']
        self.service = None
        self.creds = None
        
    def authenticate(self):
        """
        Authenticate with Gmail API using OAuth 2.0
        Returns True if successful
        """
        # Load existing token if available
        if os.path.exists(self.token_file):
            self.creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
        
        # Refresh or create new credentials
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                if not os.path.exists(self.credentials_file):
                    raise FileNotFoundError(
                        f"Credentials file not found: {self.credentials_file}\n"
                        "Please download OAuth credentials from Google Cloud Console"
                    )
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, self.scopes
                )
                self.creds = flow.run_local_server(port=0)
            
            # Save credentials for next run
            with open(self.token_file, 'w') as token:
                token.write(self.creds.to_json())
        
        # Build Gmail service
        self.service = build('gmail', 'v1', credentials=self.creds)
        return True
    
    def search_emails(self, query, max_results=50):
        """
        Search for emails matching query
        
        Args:
            query: Gmail search query (e.g., "subject:resume has:attachment")
            max_results: Maximum number of emails to return
            
        Returns:
            List of email message IDs
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            results = self.service.users().messages().list(
                userId='me',
                q=query,
                maxResults=max_results
            ).execute()
            
            messages = results.get('messages', [])
            return [msg['id'] for msg in messages]
        
        except Exception as e:
            print(f"Error searching emails: {e}")
            return []
    
    def get_email(self, message_id):
        """
        Get full email content by message ID
        
        Args:
            message_id: Gmail message ID
            
        Returns:
            Dictionary with email data
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            message = self.service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()
            
            # Extract headers
            headers = message['payload']['headers']
            subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
            sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown')
            date = next((h['value'] for h in headers if h['name'] == 'Date'), '')
            
            # Extract body
            body = self._extract_body(message['payload'])
            
            # Extract attachments
            attachments = self._extract_attachments(message['payload'], message_id)
            
            return {
                'id': message_id,
                'subject': subject,
                'from': sender,
                'date': date,
                'body': body,
                'attachments': attachments
            }
        
        except Exception as e:
            print(f"Error getting email {message_id}: {e}")
            return None
    
    def _extract_body(self, payload):
        """Extract email body from payload"""
        body = ""
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part['mimeType'] == 'text/plain':
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
                        break
                elif part['mimeType'] == 'text/html' and not body:
                    if 'data' in part['body']:
                        body = base64.urlsafe_b64decode(part['body']['data']).decode('utf-8', errors='ignore')
        else:
            if 'body' in payload and 'data' in payload['body']:
                body = base64.urlsafe_b64decode(payload['body']['data']).decode('utf-8', errors='ignore')
        
        return body
    
    def _extract_attachments(self, payload, message_id):
        """Extract attachment information"""
        attachments = []
        
        if 'parts' in payload:
            for part in payload['parts']:
                if part.get('filename'):
                    attachment_id = part['body'].get('attachmentId')
                    if attachment_id:
                        attachments.append({
                            'filename': part['filename'],
                            'mimeType': part['mimeType'],
                            'attachmentId': attachment_id,
                            'messageId': message_id
                        })
        
        return attachments
    
    def download_attachment(self, message_id, attachment_id, filename, output_dir='downloads'):
        """
        Download an email attachment
        
        Args:
            message_id: Gmail message ID
            attachment_id: Attachment ID
            filename: Name to save file as
            output_dir: Directory to save attachment
            
        Returns:
            Path to downloaded file
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            # Create output directory if needed
            os.makedirs(output_dir, exist_ok=True)
            
            # Get attachment data
            attachment = self.service.users().messages().attachments().get(
                userId='me',
                messageId=message_id,
                id=attachment_id
            ).execute()
            
            # Decode and save
            file_data = base64.urlsafe_b64decode(attachment['data'])
            file_path = os.path.join(output_dir, filename)
            
            with open(file_path, 'wb') as f:
                f.write(file_data)
            
            return file_path
        
        except Exception as e:
            print(f"Error downloading attachment: {e}")
            return None


if __name__ == "__main__":
    # Test the connector
    connector = GmailConnector()
    if connector.authenticate():
        print("✓ Successfully authenticated with Gmail")
        
        # Search for emails
        emails = connector.search_emails("subject:(resume OR application)", max_results=5)
        print(f"✓ Found {len(emails)} emails")
        
        # Get first email details
        if emails:
            email_data = connector.get_email(emails[0])
            if email_data:
                print(f"\nFirst email:")
                print(f"  Subject: {email_data['subject']}")
                print(f"  From: {email_data['from']}")
                print(f"  Attachments: {len(email_data['attachments'])}")
