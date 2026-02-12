"""
Google Sheets Writer
Handles writing data to Google Sheets
"""
import os
from typing import List, Dict, Any
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

class SheetsWriter:
    """Write structured data to Google Sheets"""
    
    def __init__(self, credentials_file='credentials.json', token_file='token.json', scopes=None):
        """
        Initialize Sheets writer
        
        Args:
            credentials_file: Path to OAuth credentials JSON
            token_file: Path to store/load OAuth token
            scopes: List of Google Sheets API scopes
        """
        self.credentials_file = credentials_file
        self.token_file = token_file
        self.scopes = scopes or ['https://www.googleapis.com/auth/spreadsheets']
        self.service = None
        self.creds = None
    
    def authenticate(self):
        """Authenticate with Google Sheets API"""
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
        
        # Build Sheets service
        self.service = build('sheets', 'v4', credentials=self.creds)
        return True
    
    def create_spreadsheet(self, title: str) -> str:
        """
        Create a new spreadsheet
        
        Args:
            title: Spreadsheet title
            
        Returns:
            Spreadsheet ID
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            spreadsheet = {
                'properties': {
                    'title': title
                }
            }
            
            result = self.service.spreadsheets().create(
                body=spreadsheet,
                fields='spreadsheetId'
            ).execute()
            
            return result.get('spreadsheetId')
        
        except Exception as e:
            print(f"Error creating spreadsheet: {e}")
            return None
    
    def write_header(self, spreadsheet_id: str, fields: List[Dict[str, Any]], 
                     sheet_name: str = 'Sheet1'):
        """
        Write header row to sheet
        
        Args:
            spreadsheet_id: Google Sheets ID
            fields: List of field definitions
            sheet_name: Name of sheet to write to
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            # Extract field names
            headers = [field['name'] for field in fields]
            
            # Prepare values
            values = [headers]
            
            # Write to sheet
            body = {
                'values': values
            }
            
            result = self.service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range=f'{sheet_name}!A1',
                valueInputOption='RAW',
                body=body
            ).execute()
            
            # Format header
            self._format_header(spreadsheet_id, sheet_name, len(headers))
            
            return result
        
        except Exception as e:
            print(f"Error writing header: {e}")
            return None
    
    def write_data(self, spreadsheet_id: str, data: List[Dict[str, Any]], 
                   fields: List[Dict[str, Any]], sheet_name: str = 'Sheet1',
                   append: bool = True):
        """
        Write data rows to sheet
        
        Args:
            spreadsheet_id: Google Sheets ID
            data: List of data dictionaries
            fields: Field definitions (for ordering)
            sheet_name: Name of sheet to write to
            append: If True, append to existing data. If False, overwrite
        """
        if not self.service:
            raise Exception("Not authenticated. Call authenticate() first.")
        
        try:
            # Convert data to rows
            field_names = [field['name'] for field in fields]
            rows = []
            
            for item in data:
                row = []
                for field_name in field_names:
                    value = item.get(field_name)
                    # Convert arrays to comma-separated strings
                    if isinstance(value, list):
                        value = ', '.join(str(v) for v in value)
                    # Convert None to empty string
                    elif value is None:
                        value = ''
                    row.append(value)
                rows.append(row)
            
            # Prepare request
            body = {
                'values': rows
            }
            
            if append:
                # Append to end of sheet
                result = self.service.spreadsheets().values().append(
                    spreadsheetId=spreadsheet_id,
                    range=f'{sheet_name}!A2',
                    valueInputOption='USER_ENTERED',
                    insertDataOption='INSERT_ROWS',
                    body=body
                ).execute()
            else:
                # Overwrite starting at A2
                result = self.service.spreadsheets().values().update(
                    spreadsheetId=spreadsheet_id,
                    range=f'{sheet_name}!A2',
                    valueInputOption='USER_ENTERED',
                    body=body
                ).execute()
            
            return result
        
        except Exception as e:
            print(f"Error writing data: {e}")
            return None
    
    def _format_header(self, spreadsheet_id: str, sheet_name: str, num_columns: int):
        """Format header row with bold text and background color"""
        try:
            # Get sheet ID
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=spreadsheet_id
            ).execute()
            
            sheet_id = None
            for sheet in sheet_metadata.get('sheets', []):
                if sheet['properties']['title'] == sheet_name:
                    sheet_id = sheet['properties']['sheetId']
                    break
            
            if sheet_id is None:
                return
            
            # Format header row
            requests = [{
                'repeatCell': {
                    'range': {
                        'sheetId': sheet_id,
                        'startRowIndex': 0,
                        'endRowIndex': 1,
                        'startColumnIndex': 0,
                        'endColumnIndex': num_columns
                    },
                    'cell': {
                        'userEnteredFormat': {
                            'backgroundColor': {
                                'red': 0.2,
                                'green': 0.2,
                                'blue': 0.2
                            },
                            'textFormat': {
                                'foregroundColor': {
                                    'red': 1.0,
                                    'green': 1.0,
                                    'blue': 1.0
                                },
                                'bold': True
                            }
                        }
                    },
                    'fields': 'userEnteredFormat(backgroundColor,textFormat)'
                }
            }]
            
            body = {
                'requests': requests
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body=body
            ).execute()
        
        except Exception as e:
            print(f"Error formatting header: {e}")
    
    def get_spreadsheet_url(self, spreadsheet_id: str) -> str:
        """Get URL for spreadsheet"""
        return f"https://docs.google.com/spreadsheets/d/{spreadsheet_id}"


if __name__ == "__main__":
    # Test the writer
    writer = SheetsWriter()
    if writer.authenticate():
        print("✓ Successfully authenticated with Google Sheets")
        
        # Create test spreadsheet
        spreadsheet_id = writer.create_spreadsheet("Test Resume Data")
        if spreadsheet_id:
            print(f"✓ Created spreadsheet: {writer.get_spreadsheet_url(spreadsheet_id)}")
            
            # Test data
            test_fields = [
                {"name": "full_name", "type": "string"},
                {"name": "email", "type": "email"},
                {"name": "skills", "type": "array"}
            ]
            
            test_data = [
                {"full_name": "John Doe", "email": "john@example.com", "skills": ["Python", "JavaScript"]},
                {"full_name": "Jane Smith", "email": "jane@example.com", "skills": ["Java", "C++"]}
            ]
            
            # Write header and data
            writer.write_header(spreadsheet_id, test_fields)
            writer.write_data(spreadsheet_id, test_data, test_fields)
            
            print("✓ Data written successfully")
