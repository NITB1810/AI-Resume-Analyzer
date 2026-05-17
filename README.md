# AI Resume Analysis Engine

## Quick Start

1. **Get Groq API Key**: https://console.groq.com
2. **Edit `.env`**: Add your Groq API key
3. **Run**: Double-click `RUN_NOW.bat`
4. **Open**: http://localhost:8501

## Requirements

- Groq API Key (free)
- MySQL running

## What's Installed

- FastAPI (Backend)
- Streamlit (Frontend)
- Groq API client
- MySQL Connector
- All dependencies

## Troubleshooting

- **"GROQ_API_KEY not set"**: Edit .env and add your key
- **"Database error"**: Make sure MySQL is running
- **"Port in use"**: Edit .env and change API_PORT to 8001

## Manual Start

```powershell
# Terminal 1
cd backend
python main.py

# Terminal 2
streamlit run frontend/app.py
```

## Files

- `RUN_NOW.bat` - Start everything
- `.env` - Your configuration
- `backend/` - Backend code
- `frontend/` - Frontend code
