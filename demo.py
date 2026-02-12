"""
Demo Mode - Run the web interface without full setup
Shows the UI and functionality but with mock data
"""
from flask import Flask, render_template, request, jsonify
import json

app = Flask(__name__)
app.secret_key = 'demo-secret-key-for-testing'

# Demo mode flag
DEMO_MODE = True

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/api/authenticate', methods=['POST'])
def authenticate():
    """Mock authentication"""
    return jsonify({
        'success': True,
        'message': '✅ DEMO MODE: Authentication successful (mock)',
        'status': {
            'spreadsheet_id': 'demo-spreadsheet-id',
            'spreadsheet_url': 'https://docs.google.com/spreadsheets/d/demo',
            'fields_configured': 13,
            'temp_dir': 'downloads'
        }
    })

@app.route('/api/fields', methods=['GET', 'POST'])
def manage_fields():
    """Get or update field configuration"""
    
    if request.method == 'GET':
        # Return demo field configuration
        config = {
            "fields": [
                {"name": "full_name", "description": "Candidate's full name", "type": "string", "required": True},
                {"name": "email", "description": "Email address", "type": "email", "required": True},
                {"name": "phone", "description": "Phone number", "type": "string", "required": False},
                {"name": "current_location", "description": "Current city and country", "type": "string", "required": False},
                {"name": "experience_years", "description": "Years of experience", "type": "number", "required": False},
                {"name": "current_role", "description": "Current job title", "type": "string", "required": False},
                {"name": "skills", "description": "List of technical skills", "type": "array", "required": False},
                {"name": "education", "description": "Highest degree", "type": "string", "required": False}
            ],
            "extraction_instructions": "Extract accurately, use null if not found"
        }
        return jsonify(config)
    
    elif request.method == 'POST':
        return jsonify({
            'success': True,
            'message': '✅ DEMO MODE: Field configuration updated (mock)'
        })

@app.route('/api/process', methods=['POST'])
def process_emails():
    """Mock processing"""
    return jsonify({
        'success': True,
        'message': '✅ DEMO MODE: Processing started (mock - no actual emails processed)'
    })

@app.route('/api/status')
def get_status():
    """Mock status"""
    return jsonify({
        'processing': {
            'is_processing': False,
            'current': 10,
            'total': 10,
            'status_message': '✅ DEMO MODE: Processing complete (mock)'
        },
        'agent': {
            'spreadsheet_id': 'demo-spreadsheet-id',
            'spreadsheet_url': 'https://docs.google.com/spreadsheets/d/demo',
            'fields_configured': 8,
            'temp_dir': 'downloads'
        }
    })

@app.route('/api/create-spreadsheet', methods=['POST'])
def create_spreadsheet():
    """Mock spreadsheet creation"""
    return jsonify({
        'success': True,
        'spreadsheet_id': 'demo-spreadsheet-123',
        'url': 'https://docs.google.com/spreadsheets/d/demo-spreadsheet-123'
    })

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🚀 AI RESUME PARSER AGENT - DEMO MODE")
    print("="*60)
    print("\n⚠️  DEMO MODE ACTIVE")
    print("   - Web interface is fully functional")
    print("   - No actual Gmail/OpenAI/Sheets integration")
    print("   - Mock data for demonstration purposes")
    print("\n📌 To run with FULL functionality:")
    print("   1. Get OpenAI API key")
    print("   2. Set up Google Cloud credentials")
    print("   3. Configure .env file")
    print("   4. Run: python app.py")
    print("\n🌐 Opening web interface at: http://localhost:5000")
    print("="*60 + "\n")
    
    app.run(debug=True, port=5000, host='0.0.0.0')
