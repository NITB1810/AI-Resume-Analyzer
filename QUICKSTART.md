# AI Resume Analysis Engine - Quick Start Guide

## Installation Complete ✅

All dependencies have been successfully installed!

## Prerequisites

1. **Groq API Key** - Get it from https://console.groq.com
2. **MySQL Server** - Must be running on localhost:3306
3. **Python 3.9+** - Already installed

## Setup Instructions

### Step 1: Configure Environment Variables

Edit `.env` file and add your Groq API key:

```
GROQ_API_KEY=your_api_key_here
GROQ_MODEL=mixtral-8x7b-32768
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=resume_analysis
API_HOST=127.0.0.1
API_PORT=8000
STREAMLIT_HOST=localhost
STREAMLIT_PORT=8501
```

### Step 2: Initialize MySQL Database

1. Open MySQL Command Line or MySQL Workbench
2. Run the schema file:
   ```sql
   source database/schema.sql
   ```

Or manually create the database:
```sql
CREATE DATABASE resume_analysis;
USE resume_analysis;
-- Run the SQL commands from database/schema.sql
```

### Step 3: Start the Application

**Option A: Automatic (Recommended)**
```bash
Double-click RUN_NOW.bat
```

**Option B: Manual Start**

Terminal 1 - Start Backend:
```bash
cd backend
python main.py
```

Terminal 2 - Start Frontend:
```bash
streamlit run frontend/app.py
```

### Step 4: Access the Application

- **Frontend**: http://localhost:8501
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Features

### 📤 Upload & Extract
- Upload PDF, DOCX, or TXT resumes
- Automatic text extraction
- Candidate information parsing
- Skills extraction

### 🔍 Job Matching
- Enter job descriptions
- Automatic JD profile extraction
- Match candidates with jobs
- Skill-based scoring

### 📊 Analytics Dashboard
- Match score distribution
- Seniority level breakdown
- Domain distribution
- Experience analysis
- Top skills visualization

### ⚙️ Filters & Export
- Filter by match score
- Filter by domain
- Filter by seniority level
- Export to CSV
- Export to JSON
- Export to Excel

## Troubleshooting

### "GROQ_API_KEY not set"
- Edit `.env` and add your Groq API key
- Restart the application

### "Database error"
- Make sure MySQL is running
- Check database credentials in `.env`
- Run schema.sql to initialize database

### "Port in use"
- Edit `.env` and change API_PORT to 8001 or another available port
- Or kill the process using the port

### "Module not found"
- Run: `pip install -r requirements.txt`

## File Structure

```
d:\New folder (2)\
├── backend/
│   ├── main.py              # FastAPI application
│   ├── resume_analyzer.py   # Resume processing logic
│   └── database.py          # Database manager
├── frontend/
│   └── app.py               # Streamlit UI
├── database/
│   └── schema.sql           # MySQL schema
├── config/
│   └── prompt.txt           # LLM prompt template
├── .env                     # Configuration
├── requirements.txt         # Python dependencies
└── RUN_NOW.bat             # Quick start script
```

## API Endpoints

### POST /upload-resumes
Upload and extract resume data
```bash
curl -X POST "http://localhost:8000/upload-resumes" \
  -F "files=@resume.pdf"
```

### POST /match-all-candidates
Match candidates with job description
```bash
curl -X POST "http://localhost:8000/match-all-candidates" \
  -H "Content-Type: application/json" \
  -d '{"job_description": "..."}'
```

### GET /extracted-candidates
Get all extracted candidates
```bash
curl "http://localhost:8000/extracted-candidates"
```

### POST /clear-candidates
Clear extracted candidates
```bash
curl -X POST "http://localhost:8000/clear-candidates"
```

## System Requirements

- **RAM**: 4GB minimum (8GB recommended)
- **Storage**: 2GB free space
- **Internet**: Required for Groq API calls
- **Database**: MySQL 5.7+

## Performance Tips

1. **Batch Processing**: Upload 5-10 resumes at a time for optimal performance
2. **JD Matching**: Keep job descriptions under 2000 characters
3. **Database**: Regularly backup your database
4. **API Rate Limiting**: Groq API has rate limits, be mindful of usage

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review backend logs in terminal
3. Check Streamlit logs in browser console

## License

This project is for educational purposes.

---

**Version**: 1.0.0
**Last Updated**: 2024
