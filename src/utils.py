"""
Utility functions
"""
import os
import json
from datetime import datetime
from typing import Dict, Any

def load_json_config(file_path: str) -> Dict[str, Any]:
    """Load JSON configuration file"""
    try:
        with open(file_path, 'r') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading config from {file_path}: {e}")
        return {}

def save_json_config(data: Dict[str, Any], file_path: str):
    """Save JSON configuration file"""
    try:
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            json.dump(data, f, indent=2)
        return True
    except Exception as e:
        print(f"Error saving config to {file_path}: {e}")
        return False

def ensure_dir(directory: str):
    """Ensure directory exists"""
    os.makedirs(directory, exist_ok=True)

def clean_filename(filename: str) -> str:
    """Clean filename to be filesystem-safe"""
    import re
    # Remove any non-alphanumeric characters except .-_
    cleaned = re.sub(r'[^\w\s.-]', '', filename)
    # Replace spaces with underscores
    cleaned = cleaned.replace(' ', '_')
    return cleaned

def format_timestamp(dt: datetime = None) -> str:
    """Format timestamp for display"""
    if dt is None:
        dt = datetime.now()
    return dt.strftime('%Y-%m-%d %H:%M:%S')

def log_message(message: str, level: str = "INFO"):
    """Log a message with timestamp"""
    timestamp = format_timestamp()
    print(f"[{timestamp}] {level}: {message}")

class ProgressTracker:
    """Track progress of batch operations"""
    
    def __init__(self, total: int, description: str = "Processing"):
        self.total = total
        self.current = 0
        self.description = description
        self.start_time = datetime.now()
    
    def update(self, increment: int = 1):
        """Update progress"""
        self.current += increment
        percentage = (self.current / self.total) * 100
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        if self.current > 0:
            eta = (elapsed / self.current) * (self.total - self.current)
            eta_str = f"{int(eta)}s"
        else:
            eta_str = "N/A"
        
        print(f"\r{self.description}: {self.current}/{self.total} ({percentage:.1f}%) - ETA: {eta_str}", end='')
        
        if self.current >= self.total:
            print()  # New line when complete
    
    def finish(self):
        """Mark as finished"""
        self.current = self.total
        elapsed = (datetime.now() - self.start_time).total_seconds()
        print(f"\n✓ Completed in {elapsed:.1f}s")
