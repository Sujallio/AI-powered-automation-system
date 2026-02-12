# AI Resume Parser Agent

An intelligent AI agent that automatically reads job applications and resumes from Gmail, extracts structured information using LLM, and outputs data to Google Sheets.

## Features

- 🔐 **Gmail Integration**: Secure OAuth authentication to read emails
- 📄 **Resume Parsing**: Extracts text from PDF, DOCX, and plain text resumes
- 🤖 **AI-Powered Extraction**: Uses LLM to dynamically extract fields defined at runtime
- 📊 **Google Sheets Integration**: Automatically populates spreadsheet with structured data
- ⚙️ **Dynamic Configuration**: Define extraction fields at runtime without code changes
- 🌐 **Web Interface**: User-friendly dashboard for monitoring and configuration

## Architecture

```
Gmail API → Email Fetcher → Document Parser → LLM Extractor → Google Sheets API
                                                    ↑
                                            Field Configuration
```

## Tech Stack

- **Backend**: Python 3.10+
- **Framework**: Flask (API server)
- **LLM**: OpenAI GPT-4 / Google Gemini
- **APIs**: Gmail API, Google Sheets API
- **Libraries**: 
  - `google-auth` - OAuth authentication
  - `google-api-python-client` - Google APIs
  - `openai` - OpenAI API
  - `PyPDF2` / `pdfplumber` - PDF parsing
  - `python-docx` - DOCX parsing
  - `flask` - Web framework

## Getting Started

### Prerequisites

1. Python 3.10 or higher
2. Google Cloud Project with Gmail & Sheets APIs enabled
3. OpenAI API key or Google AI API key

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys
```

### Configuration

1. **Google Cloud Setup**:
   - Create a project in Google Cloud Console
   - Enable Gmail API and Google Sheets API
   - Create OAuth 2.0 credentials
   - Download credentials as `credentials.json`

2. **API Keys**:
   - Get OpenAI API key from https://platform.openai.com
   - Add to `.env` file

3. **Field Configuration**:
   - Edit `config/extraction_fields.json` to define fields to extract

### Running the Agent

```bash
# Run the web interface
python app.py

# Run the agent in CLI mode
python agent.py --process-emails

# Run with custom field configuration
python agent.py --fields-config custom_fields.json
```

## Usage

### Web Interface

1. Navigate to `http://localhost:5000`
2. Authenticate with Google (first time only)
3. Configure extraction fields
4. Select target Google Sheet
5. Start processing emails

### API Endpoints

- `POST /api/process` - Process emails manually
- `GET /api/status` - Check agent status
- `POST /api/configure-fields` - Update extraction fields
- `GET /api/results` - Get processed results

## Project Structure

```
.
├── app.py                  # Flask web application
├── agent.py               # Main agent logic
├── config/
│   ├── extraction_fields.json  # Field definitions
│   └── settings.py        # Application settings
├── src/
│   ├── gmail_connector.py     # Gmail API integration
│   ├── document_parser.py     # Document text extraction
│   ├── llm_extractor.py      # LLM-based field extraction
│   ├── sheets_writer.py      # Google Sheets integration
│   └── utils.py              # Utility functions
├── templates/             # HTML templates
├── static/               # CSS, JS, images
├── credentials.json      # Google OAuth credentials (gitignored)
├── token.json           # OAuth token (gitignored)
└── requirements.txt     # Python dependencies
```

## Example Field Configuration

```json
{
  "fields": [
    {
      "name": "full_name",
      "description": "Candidate's full name",
      "type": "string"
    },
    {
      "name": "email",
      "description": "Email address",
      "type": "email"
    },
    {
      "name": "phone",
      "description": "Phone number",
      "type": "string"
    },
    {
      "name": "experience_years",
      "description": "Years of professional experience",
      "type": "number"
    },
    {
      "name": "skills",
      "description": "List of technical skills",
      "type": "array"
    },
    {
      "name": "education",
      "description": "Highest education degree",
      "type": "string"
    }
  ]
}
```

## Security

- OAuth tokens stored securely in `token.json`
- API keys should be kept in `.env` (never commit to git)
- Follows Google API best practices for authentication

## License

MIT License
