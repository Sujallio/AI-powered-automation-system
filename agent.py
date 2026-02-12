"""
Main Agent Logic
Orchestrates the entire pipeline: Gmail -> Parse -> Extract -> Sheets
"""
import os
import sys
import json
from datetime import datetime
from typing import List, Dict, Any

from src.gmail_connector import GmailConnector
from src.document_parser import DocumentParser
from src.llm_extractor import LLMExtractor
from src.sheets_writer import SheetsWriter
from src.utils import load_json_config, ensure_dir, log_message, ProgressTracker
from config.settings import (
    GMAIL_SEARCH_QUERY, 
    MAX_EMAILS_PER_RUN,
    FIELDS_CONFIG_PATH,
    TEMP_DOWNLOAD_DIR,
    SPREADSHEET_ID,
    SHEET_NAME,
    GOOGLE_CREDENTIALS_FILE,
    GOOGLE_TOKEN_FILE,
    SCOPES
)

class ResumeParserAgent:
    """Main agent that orchestrates the resume parsing pipeline"""
    
    def __init__(self, spreadsheet_id: str = None):
        """
        Initialize the agent
        
        Args:
            spreadsheet_id: Google Sheets ID (optional, uses config if not provided)
        """
        self.spreadsheet_id = spreadsheet_id or SPREADSHEET_ID
        
        # Initialize components
        self.gmail = GmailConnector(GOOGLE_CREDENTIALS_FILE, GOOGLE_TOKEN_FILE, SCOPES)
        self.parser = DocumentParser()
        self.extractor = LLMExtractor()
        self.sheets = SheetsWriter(GOOGLE_CREDENTIALS_FILE, GOOGLE_TOKEN_FILE, SCOPES)
        
        # Load field configuration
        self.fields_config = load_json_config(FIELDS_CONFIG_PATH)
        if not self.fields_config:
            raise ValueError(f"Failed to load field configuration from {FIELDS_CONFIG_PATH}")
        
        # Ensure temp directory exists
        ensure_dir(TEMP_DOWNLOAD_DIR)
    
    def authenticate(self):
        """Authenticate with all services"""
        log_message("Authenticating with Google services...")
        self.gmail.authenticate()
        self.sheets.authenticate()
        log_message("✓ Authentication successful")
    
    def process_emails(self, max_emails: int = MAX_EMAILS_PER_RUN, 
                       search_query: str = GMAIL_SEARCH_QUERY):
        """
        Main processing pipeline
        
        Args:
            max_emails: Maximum number of emails to process
            search_query: Gmail search query
        """
        log_message(f"Starting email processing (max: {max_emails})")
        log_message(f"Search query: {search_query}")
        
        # Step 1: Search for emails
        log_message("Searching for emails...")
        email_ids = self.gmail.search_emails(search_query, max_emails)
        log_message(f"✓ Found {len(email_ids)} emails")
        
        if not email_ids:
            log_message("No emails found matching the query")
            return
        
        # Step 2: Process each email
        extracted_data = []
        progress = ProgressTracker(len(email_ids), "Processing emails")
        
        for email_id in email_ids:
            try:
                # Get email data
                email_data = self.gmail.get_email(email_id)
                if not email_data:
                    progress.update()
                    continue
                
                log_message(f"\nProcessing: {email_data['subject']}")
                
                # Process attachments
                resume_text = ""
                for attachment in email_data['attachments']:
                    # Download attachment
                    file_path = self.gmail.download_attachment(
                        email_data['id'],
                        attachment['attachmentId'],
                        attachment['filename'],
                        TEMP_DOWNLOAD_DIR
                    )
                    
                    if file_path:
                        # Parse document
                        text = self.parser.parse_file(file_path)
                        if text:
                            resume_text += text + "\n"
                            log_message(f"  ✓ Parsed {attachment['filename']}")
                
                # Also include email body as context
                email_body = self.parser.parse_email_body(email_data['body'])
                
                # Extract fields using LLM
                if resume_text or email_body:
                    extracted = self.extractor.extract_fields(
                        resume_text or email_body,
                        self.fields_config,
                        context=email_body if resume_text else ""
                    )
                    
                    # Add metadata
                    extracted['_email_subject'] = email_data['subject']
                    extracted['_email_from'] = email_data['from']
                    extracted['_email_date'] = email_data['date']
                    extracted['_processed_at'] = datetime.now().isoformat()
                    
                    extracted_data.append(extracted)
                    log_message(f"  ✓ Extracted data for {extracted.get('full_name', 'Unknown')}")
                
                progress.update()
            
            except Exception as e:
                log_message(f"Error processing email {email_id}: {e}", "ERROR")
                progress.update()
                continue
        
        progress.finish()
        
        # Step 3: Write to Google Sheets
        if extracted_data:
            log_message(f"\nWriting {len(extracted_data)} records to Google Sheets...")
            
            # Add metadata fields to config
            all_fields = self.fields_config['fields'] + [
                {"name": "_email_subject", "type": "string"},
                {"name": "_email_from", "type": "string"},
                {"name": "_email_date", "type": "string"},
                {"name": "_processed_at", "type": "string"}
            ]
            
            # Check if we need to create spreadsheet
            if not self.spreadsheet_id:
                log_message("Creating new spreadsheet...")
                self.spreadsheet_id = self.sheets.create_spreadsheet(
                    f"Resume Applications - {datetime.now().strftime('%Y-%m-%d')}"
                )
                log_message(f"✓ Created: {self.sheets.get_spreadsheet_url(self.spreadsheet_id)}")
                
                # Write header
                self.sheets.write_header(self.spreadsheet_id, all_fields, SHEET_NAME)
            
            # Write data
            self.sheets.write_data(
                self.spreadsheet_id,
                extracted_data,
                all_fields,
                SHEET_NAME,
                append=True
            )
            
            log_message(f"✓ Data written to: {self.sheets.get_spreadsheet_url(self.spreadsheet_id)}")
        else:
            log_message("No data extracted from emails")
    
    def get_status(self) -> Dict[str, Any]:
        """Get current agent status"""
        return {
            "spreadsheet_id": self.spreadsheet_id,
            "spreadsheet_url": self.sheets.get_spreadsheet_url(self.spreadsheet_id) if self.spreadsheet_id else None,
            "fields_configured": len(self.fields_config.get('fields', [])),
            "temp_dir": TEMP_DOWNLOAD_DIR
        }


def main():
    """Main entry point for CLI"""
    import argparse
    
    parser = argparse.ArgumentParser(description='AI Resume Parser Agent')
    parser.add_argument('--process-emails', action='store_true', help='Process emails from Gmail')
    parser.add_argument('--max-emails', type=int, default=MAX_EMAILS_PER_RUN, help='Maximum emails to process')
    parser.add_argument('--search-query', type=str, default=GMAIL_SEARCH_QUERY, help='Gmail search query')
    parser.add_argument('--spreadsheet-id', type=str, help='Google Sheets ID')
    parser.add_argument('--fields-config', type=str, help='Path to custom fields config JSON')
    
    args = parser.parse_args()
    
    try:
        # Initialize agent
        agent = ResumeParserAgent(spreadsheet_id=args.spreadsheet_id)
        
        # Update field config if custom provided
        if args.fields_config:
            agent.fields_config = load_json_config(args.fields_config)
        
        # Authenticate
        agent.authenticate()
        
        # Process emails
        if args.process_emails:
            agent.process_emails(
                max_emails=args.max_emails,
                search_query=args.search_query
            )
        else:
            # Print status
            status = agent.get_status()
            print("\n=== Agent Status ===")
            print(json.dumps(status, indent=2))
            print("\nUse --process-emails to start processing")
    
    except Exception as e:
        log_message(f"Fatal error: {e}", "ERROR")
        sys.exit(1)


if __name__ == "__main__":
    main()
