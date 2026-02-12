# AI Resume Parser Agent - Setup Guide

## Quick Start Guide

Follow these steps to get your AI Resume Parser Agent up and running!

### 📋 Prerequisites Checklist

Before you start, make sure you have:
- [ ] Python 3.10 or higher installed
- [ ] A Google Cloud account
- [ ] An OpenAI API account

---

## Step 1: Install Python Dependencies

Open your terminal in the project directory and run:

```bash
pip install -r requirements.txt
```

This will install all required packages including Flask, OpenAI, and Google APIs.

---

## Step 2: Set Up Google Cloud APIs

### 2.1 Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Create Project"
3. Name it something like "Resume Parser Agent"
4. Click "Create"

### 2.2 Enable Required APIs

1. In your project, go to **APIs & Services > Library**
2. Search for and enable:
   - **Gmail API**
   - **Google Sheets API**

### 2.3 Create OAuth 2.0 Credentials

1. Go to **APIs & Services > Credentials**
2. Click **"Create Credentials"** > **"OAuth client ID"**
3. If prompted, configure the OAuth consent screen:
   - Choose "External" user type
   - Fill in app name (e.g., "Resume Parser")
   - Add your email as developer contact
   - Click "Save and Continue"
   - On Scopes page, click "Save and Continue"
   - Add yourself as a test user
   - Click "Save and Continue"

4. Back in Credentials, click **"Create Credentials"** > **"OAuth client ID"**
5. Choose **"Desktop app"** as application type
6. Name it "Resume Parser Desktop"
7. Click **"Create"**
8. Click **"Download JSON"**
9. **Important**: Rename the downloaded file to `credentials.json`
10. **Move `credentials.json` to your project root directory**

---

## Step 3: Get OpenAI API Key

1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in
3. Go to **API Keys** section
4. Click **"Create new secret key"**
5. Copy the key (you won't see it again!)

---

## Step 4: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   copy .env.example .env
   ```

2. Open `.env` in a text editor

3. Add your OpenAI API key:
   ```
   OPENAI_API_KEY=sk-your-actual-api-key-here
   ```

4. (Optional) Add a secure Flask secret key:
   ```
   FLASK_SECRET_KEY=your-random-secret-key
   ```
   You can generate one with Python:
   ```bash
   python -c "import secrets; print(secrets.token_hex(32))"
   ```

5. Save the `.env` file

---

## Step 5: Test the Setup

### Test Gmail Connector:
```bash
python src/gmail_connector.py
```
- This will open a browser for Google authentication
- Grant the necessary permissions
- If successful, you'll see: "✓ Successfully authenticated with Gmail"

### Test Document Parser:
```bash
python src/document_parser.py
```

### Test LLM Extractor (requires OpenAI API key):
```bash
python src/llm_extractor.py
```
- If successful, you'll see extracted sample data in JSON format

---

## Step 6: Run the Application

### Option A: Web Interface (Recommended)

1. Start the Flask server:
   ```bash
   python app.py
   ```

2. Open your browser and go to:
   ```
   http://localhost:5000
   ```

3. Follow the web interface:
   - Step 1: Authenticate with Google
   - Step 2: Configure extraction fields
   - Step 3: Process emails

### Option B: Command Line

```bash
# Process emails
python agent.py --process-emails

# Process with custom settings
python agent.py --process-emails --max-emails 20 --search-query "subject:application"
```

---

## Step 7: First Run Workflow

1. **Authenticate**: On first run, you'll be prompted to authenticate with Google
   - A browser window will open
   - Select your Google account
   - Click "Allow" to grant permissions
   - The app will save your credentials for future use

2. **Configure Fields**: 
   - The default configuration includes common fields (name, email, skills, etc.)
   - You can customize in `config/extraction_fields.json`
   - Or use the web interface to add/modify fields

3. **Set Up Google Sheet**:
   - Option 1: Let the app create a new sheet automatically
   - Option 2: Create a sheet manually and provide its ID
     - Sheet ID is in the URL: `docs.google.com/spreadsheets/d/SHEET_ID/edit`

4. **Process Emails**:
   - The agent will search your Gmail for matching emails
   - Download attachments (resumes)
   - Extract text from PDFs/DOCX files
   - Use AI to extract structured data
   - Write results to Google Sheets

---

## 🧪 Testing with Sample Data

To test without real emails:

1. Create a test email in your Gmail with a resume attached
2. Add subject line with keywords like "application" or "resume"
3. Run the agent with:
   ```bash
   python agent.py --process-emails --max-emails 1
   ```

---

## 📁 Project Structure

```
.
├── app.py                      # Web application
├── agent.py                    # Main agent logic (CLI)
├── requirements.txt            # Python dependencies
├── .env                        # Your API keys (DO NOT COMMIT!)
├── credentials.json            # Google OAuth (DO NOT COMMIT!)
├── config/
│   ├── extraction_fields.json  # Field definitions
│   └── settings.py            # App settings
├── src/
│   ├── gmail_connector.py     # Gmail API
│   ├── document_parser.py     # PDF/DOCX parsing
│   ├── llm_extractor.py       # AI extraction
│   ├── sheets_writer.py       # Google Sheets API
│   └── utils.py               # Utilities
├── templates/
│   └── index.html             # Web UI
└── static/
    ├── style.css              # Styles
    └── script.js              # Frontend logic
```

---

## ⚙️ Customizing Field Extraction

Edit `config/extraction_fields.json` to customize what data to extract:

```json
{
  "fields": [
    {
      "name": "field_name",
      "description": "What to extract",
      "type": "string|email|number|array|url",
      "required": true
    }
  ]
}
```

The AI will dynamically extract these fields at runtime!

---

## 🔧 Troubleshooting

### "credentials.json not found"
- Make sure you downloaded OAuth credentials from Google Cloud
- Rename it to exactly `credentials.json`
- Place it in the project root directory

### "OPENAI_API_KEY not set"
- Check your `.env` file exists
- Make sure the key is correct
- No quotes needed around the key value

### "Failed to parse PDF"
- Some PDFs are image-based and need OCR
- Try with a text-based PDF first
- Check if the PDF is corrupted

### Gmail authentication keeps prompting
- Delete `token.json` and re-authenticate
- Make sure you granted all permissions
- Check if you added yourself as a test user in OAuth consent screen

### No emails found
- Check your search query syntax
- Verify emails exist in your Gmail
- Try a simpler query like: `has:attachment`

---

## 🚀 Advanced Usage

### Custom Search Queries

Gmail search syntax examples:
```
subject:(resume OR application) has:attachment
from:hr@company.com has:attachment
after:2024/01/01 subject:job has:attachment
```

### Batch Processing

Process specific number of emails:
```bash
python agent.py --process-emails --max-emails 100
```

### Using Different LLM Models

Edit `.env`:
```
LLM_MODEL=gpt-4-turbo-preview
# Or
LLM_MODEL=gpt-3.5-turbo  # Cheaper but less accurate
```

---

## 💡 Tips for Best Results

1. **Use Descriptive Field Descriptions**: The AI uses field descriptions to understand what to extract
2. **Test with Small Batches**: Start with `--max-emails 5` to verify everything works
3. **Monitor API Costs**: Each email processed uses OpenAI API tokens
4. **Regular Backups**: Export your Google Sheet data regularly
5. **Review Results**: AI extraction isn't perfect - review and correct as needed

---

## 📞 Support

If you encounter issues:
1. Check this guide's troubleshooting section
2. Review error messages in the terminal
3. Check the `.env` file is configured correctly
4. Verify Google Cloud APIs are enabled
5. Make sure your OpenAI account has credits

---

## 🎉 You're Ready!

Your AI Resume Parser Agent is now set up and ready to automate resume processing.

Run `python app.py` and open http://localhost:5000 to get started!
