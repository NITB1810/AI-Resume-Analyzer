# FastAPI Swagger Documentation Guide

## Access Swagger UI

Once the backend is running, open your browser and go to:
```
http://localhost:8000/docs
```

You'll see the interactive Swagger UI with all available endpoints.

---

## Endpoint 1: Upload Resumes

**Endpoint:** `POST /api/upload-resumes`

### How to Use in Swagger:

1. Click on the **"POST /api/upload-resumes"** endpoint to expand it
2. Click the **"Try it out"** button
3. Click the **"Choose Files"** button
4. Select one or more resume files (PDF, DOCX, or TXT format)
5. Click the **"Execute"** button

### Example Response:
```json
{
  "status": "success",
  "total_uploaded": 3,
  "processed": 3,
  "candidates": [
    {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "domain": "Software Engineering",
      "experience": "5",
      "skills": ["python", "javascript", "react", "node.js", "docker"]
    },
    {
      "id": 2,
      "name": "Jane Smith",
      "email": "jane@example.com",
      "domain": "Data Science",
      "experience": "3",
      "skills": ["python", "pandas", "machine learning", "tensorflow"]
    }
  ],
  "errors": []
}
```

### What Happens:
- Files are uploaded and processed
- Candidate information is extracted (name, email, phone, skills, experience)
- Data is stored in MySQL database
- Returns list of processed candidates with their database IDs

---

## Endpoint 2: Process Job Description

**Endpoint:** `POST /api/process-jd`

### How to Use in Swagger:

1. Click on the **"POST /api/process-jd"** endpoint
2. Click **"Try it out"**
3. In the **"job_description"** text field, paste a complete job description
4. Click **"Execute"**

### Example Input:
```
Senior Python Developer

We are looking for an experienced Python developer with 5+ years of experience.

Required Skills:
- Python (expert level)
- FastAPI or Django
- PostgreSQL
- Docker & Kubernetes
- REST API design
- Git

Preferred Skills:
- Machine Learning experience
- AWS cloud services
- Microservices architecture

Responsibilities:
- Design and develop scalable backend systems
- Write clean, maintainable code
- Collaborate with team members
- Participate in code reviews
```

### Example Response:
```json
{
  "status": "success",
  "role": "Senior Python Developer",
  "domain": "Backend Development",
  "required_skills": [
    "python",
    "fastapi",
    "django",
    "postgresql",
    "docker",
    "kubernetes",
    "rest api"
  ],
  "preferred_skills": [
    "machine learning",
    "aws",
    "microservices"
  ],
  "min_experience": "5+ years"
}
```

### What Happens:
- Job description is parsed and analyzed
- Skills are extracted and categorized (required vs preferred)
- Domain and experience requirements are identified
- Returns structured job profile

---

## Endpoint 3: Match Candidates

**Endpoint:** `POST /api/match-candidates`

### How to Use in Swagger:

1. Click on the **"POST /api/match-candidates"** endpoint
2. Click **"Try it out"**
3. Fill in the form fields:
   - **job_role**: Enter the job title (e.g., "Senior Python Developer")
   - **job_description**: Paste the complete job description
4. Click **"Execute"**

### Example Input:
```
job_role: Senior Python Developer
job_description: [paste job description from above]
```

### Example Response:
```json
{
  "total_candidates": 5,
  "matched_candidates": 5,
  "top_candidates": [
    {
      "rank": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+1-555-0123",
      "match_score": 92,
      "skills": ["python", "fastapi", "postgresql", "docker", "kubernetes"],
      "experience": "5",
      "domain": "Backend Development",
      "seniority": "Senior",
      "reasoning": {
        "skill_match": "Matched 5/7 required skills",
        "experience_match": "5 years of experience",
        "description": "Excellent match for the role. Candidate has strong Python expertise with FastAPI and Docker experience. Meets all core requirements.",
        "area_to_improve": "AWS cloud services experience",
        "strengths": [
          "Possesses 5 required skills including python, fastapi, postgresql",
          "Has 5 years of relevant experience",
          "Strong technical expertise aligned with role requirements"
        ],
        "gaps": [
          "Missing 2 required skills: aws, microservices"
        ]
      }
    },
    {
      "rank": 2,
      "name": "Jane Smith",
      "email": "jane@example.com",
      "phone": "+1-555-0124",
      "match_score": 78,
      "skills": ["python", "django", "postgresql", "docker"],
      "experience": "4",
      "domain": "Backend Development",
      "seniority": "Mid-Level",
      "reasoning": {
        "skill_match": "Matched 4/7 required skills",
        "experience_match": "4 years of experience",
        "description": "Good match with solid Python background. Has Django experience but lacks FastAPI. Experience is slightly below requirement.",
        "area_to_improve": "FastAPI framework and Kubernetes orchestration",
        "strengths": [
          "Possesses 4 required skills including python, django, postgresql",
          "Has 4 years of relevant experience"
        ],
        "gaps": [
          "Missing 3 required skills: fastapi, kubernetes, rest api",
          "Experience level below requirement (4 vs 5 years)"
        ]
      }
    }
  ],
  "jd_profile": {
    "role": "Senior Python Developer",
    "domain": "Backend Development",
    "required_skills": ["python", "fastapi", "postgresql", "docker", "kubernetes"],
    "preferred_skills": ["machine learning", "aws"],
    "min_experience": "5+ years"
  },
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### What Happens:
- All uploaded candidates are matched against the job description
- Match scores are calculated based on skills and experience
- Candidates are ranked by match score
- AI-generated reasoning explains the match
- Results are saved to database and exported to CSV

---

## Endpoint 4: Dashboard Analytics

**Endpoint:** `GET /api/dashboard`

### How to Use in Swagger:

1. Click on the **"GET /api/dashboard"** endpoint
2. Click **"Try it out"**
3. Click **"Execute"** (no parameters needed)

### Example Response:
```json
{
  "status": "success",
  "total_candidates": 15,
  "domain_distribution": {
    "Backend Development": 6,
    "Data Science": 4,
    "Frontend Development": 3,
    "DevOps": 2
  },
  "seniority_distribution": {
    "Senior": 5,
    "Mid-Level": 7,
    "Junior": 3
  },
  "experience_distribution": {
    "3": 2,
    "4": 3,
    "5": 4,
    "6": 3,
    "8": 2,
    "10": 1
  },
  "average_experience": 5.4
}
```

### What Happens:
- Retrieves statistics from database
- Shows distribution of candidates by domain, seniority, and experience
- Used by frontend dashboard for visualizations

---

## Endpoint 5: Health Check

**Endpoint:** `GET /health`

### How to Use in Swagger:

1. Click on the **"GET /health"** endpoint
2. Click **"Try it out"**
3. Click **"Execute"**

### Example Response:
```json
{
  "status": "ok",
  "message": "Resume Analysis Engine is running"
}
```

---

## Complete Workflow Example

### Step 1: Upload Resumes
1. Go to `/api/upload-resumes`
2. Upload 3-5 resume files
3. Note the returned candidate IDs

### Step 2: Process Job Description
1. Go to `/api/process-jd`
2. Enter job role and description
3. Review extracted skills and requirements

### Step 3: Match Candidates
1. Go to `/api/match-candidates`
2. Enter same job role and description
3. Get ranked candidates with match scores

### Step 4: View Analytics
1. Go to `/api/dashboard`
2. See candidate distribution statistics

---

## Tips for Using Swagger

### File Upload Tips:
- Supported formats: PDF, DOCX, TXT
- Maximum file size: Depends on server configuration
- Can upload multiple files at once
- Files are processed sequentially

### Text Input Tips:
- For job descriptions, paste the complete text
- Include all sections (responsibilities, requirements, etc.)
- More detailed descriptions = better skill extraction
- Use clear formatting with bullet points

### Response Tips:
- Match scores range from 0-100
- Higher scores indicate better fit
- Check "reasoning" field for detailed explanation
- "area_to_improve" shows what candidate needs to learn

### Error Handling:
- If upload fails, check file format
- If matching fails, ensure resumes were uploaded first
- Check backend logs for detailed error messages
- Verify MySQL database is running

---

## API Response Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Bad request (missing/invalid parameters) |
| 500 | Server error (check backend logs) |

---

## Database Storage

All processed data is automatically stored in MySQL:
- **candidates** table: Uploaded resumes and extracted info
- **analysis_results** table: Matching results and scores

You can query the database directly for historical data.

---

## CSV Export

After matching candidates, a CSV file is automatically generated with:
- Rank, Name, Email, Phone
- Domain, Seniority, Experience
- Match Score, Skills
- Skill Match, Description, Area to Improve
- Strengths, Gaps

File is saved as: `matching_results_YYYYMMDD_HHMMSS.csv`

---

## Troubleshooting

### "No files provided" error
- Make sure you selected files before clicking Execute
- Try uploading one file at a time

### "No candidates in database" error
- Upload resumes first using `/api/upload-resumes`
- Check that resumes were processed successfully

### "Job description cannot be empty" error
- Paste job description in the text field
- Make sure text is not just whitespace

### Database connection error
- Verify MySQL is running
- Check `.env` file for correct credentials
- Restart backend if needed

---

## Next Steps

1. Use the Streamlit frontend at `http://localhost:8501` for a user-friendly interface
2. Or integrate these APIs into your own application
3. Check the database for historical matching results
4. Export results to CSV for further analysis

