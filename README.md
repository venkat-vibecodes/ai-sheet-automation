# AI Sheet Automation

A REST API for automating Google Sheets operations with AI-powered analysis and insights.

## Features

- 📊 **Google Sheets Integration** - Read, write, append, and manage spreadsheets
- 🤖 **AI-Powered Analysis** - Use OpenAI to analyze and extract insights from data
- 💡 **Smart Summaries** - Generate automatic summaries of spreadsheet data
- ❓ **Q&A** - Ask natural language questions about your data
- 📝 **Formula Generation** - Describe what you want and get Google Sheets formulas
- 🏷️ **Auto-Categorization** - AI-powered row categorization

## Quick Start

### 1. Prerequisites

- Python 3.10+
- Google Cloud Service Account with Sheets API enabled
- OpenAI API Key

### 2. Installation

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configuration

1. **Google Service Account**: Place your `service_account.json` in the project root.

2. **Environment Variables**: Create a `.env` file:
   ```
   OPENAI_API_KEY=sk-your-openai-api-key-here
   ```

3. **Share Your Sheet**: Share your Google Sheet with the service account email:
   ```
   sheets-automation-bot@ai-sheet-automation-483309.iam.gserviceaccount.com
   ```

### 4. Run the Server

```bash
cd app
python main.py
```

The API will be available at `http://localhost:8000`

- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## API Endpoints

### Spreadsheet Operations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/sheets/read` | Read data as dictionaries |
| POST | `/sheets/read-raw` | Read raw data (2D array) |
| POST | `/sheets/write` | Write data to sheet |
| POST | `/sheets/append` | Append rows to sheet |
| POST | `/sheets/create` | Create new spreadsheet |
| POST | `/sheets/share` | Share spreadsheet |

### AI Operations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/ai/analyze` | Custom AI analysis |
| POST | `/ai/summary` | Generate data summary |
| POST | `/ai/insights` | Extract actionable insights |
| POST | `/ai/question` | Ask questions about data |
| POST | `/ai/formula` | Generate Sheets formulas |
| POST | `/ai/categorize` | AI-powered categorization |

## Example Usage

### Read Data
```bash
curl -X POST http://localhost:8000/sheets/read \
  -H "Content-Type: application/json" \
  -d '{"spreadsheet_id": "YOUR_SPREADSHEET_ID"}'
```

### AI Analysis
```bash
curl -X POST http://localhost:8000/ai/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "spreadsheet_id": "YOUR_SPREADSHEET_ID",
    "prompt": "Find the top 3 trends in this data"
  }'
```

### Generate Formula
```bash
curl -X POST http://localhost:8000/ai/formula \
  -H "Content-Type: application/json" \
  -d '{
    "spreadsheet_id": "YOUR_SPREADSHEET_ID",
    "description": "Calculate the average of column B where column A is greater than 100"
  }'
```

## Project Structure

```
ai-sheet-automation/
├── app/
│   ├── main.py           # FastAPI application
│   ├── sheets_client.py  # Google Sheets client
│   └── ai_processor.py   # OpenAI integration
├── sample_data/          # Sample spreadsheet data
├── .env                  # Environment variables (create this)
├── .env.example          # Example environment file
├── .gitignore
├── requirements.txt
├── service_account.json  # Google credentials (do not commit!)
└── README.md
```

## Security Notes

⚠️ **Never commit sensitive files**:
- `service_account.json` - Contains your Google Cloud private key
- `.env` - Contains your OpenAI API key

These are already in `.gitignore`, but always double-check before committing.

## License

MIT
