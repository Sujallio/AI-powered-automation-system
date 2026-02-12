"""
Flask Web Application
Web interface for the Resume Parser Agent
"""
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
import json
from datetime import datetime
import threading

from agent import ResumeParserAgent
from src.utils import load_json_config, save_json_config
from config.settings import SECRET_KEY, DEBUG, PORT, FIELDS_CONFIG_PATH

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Global agent instance
agent = None
processing_status = {
    'is_processing': False,
    'current': 0,
    'total': 0,
    'status_message': ''
}

@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')

@app.route('/api/authenticate', methods=['POST'])
def authenticate():
    """Authenticate with Google services"""
    global agent
    
    try:
        spreadsheet_id = request.json.get('spreadsheet_id', '')
        
        # Initialize agent
        agent = ResumeParserAgent(spreadsheet_id=spreadsheet_id if spreadsheet_id else None)
        agent.authenticate()
        
        # Save spreadsheet ID to session
        if agent.spreadsheet_id:
            session['spreadsheet_id'] = agent.spreadsheet_id
        
        return jsonify({
            'success': True,
            'message': 'Authentication successful',
            'status': agent.get_status()
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/fields', methods=['GET', 'POST'])
def manage_fields():
    """Get or update field configuration"""
    
    if request.method == 'GET':
        # Return current field configuration
        config = load_json_config(FIELDS_CONFIG_PATH)
        return jsonify(config)
    
    elif request.method == 'POST':
        # Update field configuration
        try:
            new_config = request.json
            save_json_config(new_config, FIELDS_CONFIG_PATH)
            
            # Update agent's config if initialized
            global agent
            if agent:
                agent.fields_config = new_config
            
            return jsonify({
                'success': True,
                'message': 'Field configuration updated'
            })
        
        except Exception as e:
            return jsonify({
                'success': False,
                'error': str(e)
            }), 500

@app.route('/api/process', methods=['POST'])
def process_emails():
    """Start processing emails"""
    global agent, processing_status
    
    if processing_status['is_processing']:
        return jsonify({
            'success': False,
            'error': 'Already processing emails'
        }), 400
    
    if not agent:
        return jsonify({
            'success': False,
            'error': 'Not authenticated. Please authenticate first.'
        }), 400
    
    try:
        data = request.json
        max_emails = data.get('max_emails', 50)
        search_query = data.get('search_query', 'subject:(application OR resume) has:attachment')
        
        # Start processing in background thread
        def process_in_background():
            global processing_status
            try:
                processing_status['is_processing'] = True
                processing_status['status_message'] = 'Processing emails...'
                
                agent.process_emails(
                    max_emails=max_emails,
                    search_query=search_query
                )
                
                processing_status['status_message'] = 'Processing complete'
            except Exception as e:
                processing_status['status_message'] = f'Error: {str(e)}'
            finally:
                processing_status['is_processing'] = False
        
        thread = threading.Thread(target=process_in_background)
        thread.daemon = True
        thread.start()
        
        return jsonify({
            'success': True,
            'message': 'Processing started'
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/api/status')
def get_status():
    """Get current processing status"""
    global agent, processing_status
    
    status = {
        'processing': processing_status
    }
    
    if agent:
        status['agent'] = agent.get_status()
    
    return jsonify(status)

@app.route('/api/create-spreadsheet', methods=['POST'])
def create_spreadsheet():
    """Create a new Google Spreadsheet"""
    global agent
    
    if not agent:
        return jsonify({
            'success': False,
            'error': 'Not authenticated'
        }), 400
    
    try:
        title = request.json.get('title', f'Resume Applications - {datetime.now().strftime("%Y-%m-%d")}')
        
        spreadsheet_id = agent.sheets.create_spreadsheet(title)
        
        if spreadsheet_id:
            agent.spreadsheet_id = spreadsheet_id
            session['spreadsheet_id'] = spreadsheet_id
            
            # Write header
            all_fields = agent.fields_config['fields']
            agent.sheets.write_header(spreadsheet_id, all_fields)
            
            return jsonify({
                'success': True,
                'spreadsheet_id': spreadsheet_id,
                'url': agent.sheets.get_spreadsheet_url(spreadsheet_id)
            })
        else:
            return jsonify({
                'success': False,
                'error': 'Failed to create spreadsheet'
            }), 500
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=DEBUG, port=PORT, host='0.0.0.0')
