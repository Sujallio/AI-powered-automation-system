"""
Document Parser
Extracts text from various document formats (PDF, DOCX, TXT)
"""
import os
from typing import Optional
import PyPDF2
import pdfplumber
from docx import Document

class DocumentParser:
    """Extract text from different document formats"""
    
    def __init__(self):
        self.supported_extensions = ['.pdf', '.docx', '.txt']
    
    def parse_file(self, file_path: str) -> Optional[str]:
        """
        Parse a document and extract text
        
        Args:
            file_path: Path to document file
            
        Returns:
            Extracted text or None if failed
        """
        if not os.path.exists(file_path):
            print(f"File not found: {file_path}")
            return None
        
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext == '.pdf':
            return self._parse_pdf(file_path)
        elif ext == '.docx':
            return self._parse_docx(file_path)
        elif ext == '.txt':
            return self._parse_txt(file_path)
        else:
            print(f"Unsupported file type: {ext}")
            return None
    
    def _parse_pdf(self, file_path: str) -> Optional[str]:
        """Extract text from PDF file"""
        text = ""
        
        # Try pdfplumber first (better for complex PDFs)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if text.strip():
                return text
        except Exception as e:
            print(f"pdfplumber failed: {e}, trying PyPDF2...")
        
        # Fallback to PyPDF2
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            return text if text.strip() else None
        
        except Exception as e:
            print(f"Error parsing PDF: {e}")
            return None
    
    def _parse_docx(self, file_path: str) -> Optional[str]:
        """Extract text from DOCX file"""
        try:
            doc = Document(file_path)
            text = ""
            
            # Extract paragraphs
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            
            # Extract tables
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        text += cell.text + " "
                    text += "\n"
            
            return text if text.strip() else None
        
        except Exception as e:
            print(f"Error parsing DOCX: {e}")
            return None
    
    def _parse_txt(self, file_path: str) -> Optional[str]:
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                text = file.read()
            
            return text if text.strip() else None
        
        except Exception as e:
            print(f"Error parsing TXT: {e}")
            return None
    
    def parse_email_body(self, body: str) -> str:
        """
        Clean and parse email body text
        
        Args:
            body: Raw email body (may contain HTML)
            
        Returns:
            Cleaned text
        """
        # Remove HTML tags if present
        import re
        text = re.sub(r'<[^>]+>', '', body)
        
        # Decode HTML entities
        import html
        text = html.unescape(text)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()
        
        return text


if __name__ == "__main__":
    # Test the parser
    parser = DocumentParser()
    
    # Test with sample files (if they exist)
    test_files = ['sample.pdf', 'sample.docx', 'sample.txt']
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\nParsing {test_file}...")
            text = parser.parse_file(test_file)
            if text:
                print(f"✓ Extracted {len(text)} characters")
                print(f"Preview: {text[:200]}...")
            else:
                print("✗ Failed to extract text")
        else:
            print(f"Test file not found: {test_file}")
