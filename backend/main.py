from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List
import json
import os
import io
from dotenv import load_dotenv
from resume_analyzer import ResumeAnalyzer
from database import DatabaseManager
import PyPDF2
from docx import Document
from datetime import datetime

load_dotenv()

app = FastAPI(
    title="Resume Analysis Engine",
    version="1.0.0",
    description="AI-powered resume screening and job matching system"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
try:
    analyzer = ResumeAnalyzer()
    db = DatabaseManager()
    db.init_database()
    print("✓ All services initialized successfully")
except Exception as e:
    print(f"✗ Initialization error: {e}")
    raise

# Models
class JDProcessRequest(BaseModel):
    job_role: str
    job_description: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_role": "Senior Python Developer",
                "job_description": "We are looking for a Senior Python Developer with 5+ years experience in FastAPI and microservices architecture."
            }
        }

class JDProcessResponse(BaseModel):
    role: str
    domain: str
    required_skills: List[str]
    preferred_skills: List[str]
    min_experience: str
    job_role: str

class MatchRequest(BaseModel):
    job_role: str
    job_description: str
    candidates: List[dict]

class CandidateResult(BaseModel):
    rank: int
    name: str
    email: str
    phone: str
    match_score: int
    skills: List[str]
    experience: str
    domain: str
    seniority: str
    reasoning: dict

class MatchResponse(BaseModel):
    total_candidates: int
    matched_candidates: int
    top_candidates: List[CandidateResult]
    jd_profile: dict
    timestamp: str

# Helper function to extract text from files
def extract_text_from_file(file_content: bytes, filename: str) -> str:
    """Extract text from PDF, DOCX, or TXT files."""
    try:
        if filename.endswith('.pdf'):
            pdf_reader = PyPDF2.PdfReader(io.BytesIO(file_content))
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text()
            return text
        
        elif filename.endswith('.docx'):
            doc = Document(io.BytesIO(file_content))
            text = ""
            for para in doc.paragraphs:
                text += para.text + "\n"
            return text
        
        elif filename.endswith('.txt'):
            return file_content.decode('utf-8')
        
        else:
            raise ValueError(f"Unsupported file type: {filename}")
    except Exception as e:
        raise ValueError(f"Error extracting text from {filename}: {str(e)}")

def process_single_resume(file_content: bytes, filename: str) -> dict:
    """Process a single resume file."""
    # Extract text
    resume_text = extract_text_from_file(file_content, filename)
    
    if not resume_text.strip():
        raise ValueError(f"{filename}: No text extracted")
    
    # Extract candidate info
    candidate_info = analyzer._extract_candidate_info_llm(resume_text)
    if not candidate_info.get("name") or candidate_info.get("name") == "Unknown":
        raise ValueError(f"{filename}: Could not extract name")
    
    # Extract skills and experience
    skills = analyzer._extract_skills_from_resume(resume_text)
    experience_years = analyzer._extract_experience_years(resume_text)
    current_role = analyzer._extract_current_role_llm(resume_text)
    domain = analyzer._infer_domain(resume_text, skills)
    seniority = analyzer._infer_seniority(experience_years, current_role)
    
    # Save to database
    candidate_data = {
        "name": candidate_info.get("name", "Unknown"),
        "email": candidate_info.get("email", "N/A"),
        "phone": candidate_info.get("phone", "N/A"),
        "skills": json.dumps(skills),
        "experience_years": experience_years,
        "current_role": current_role,
        "domain": domain,
        "seniority": seniority,
        "resume_text": resume_text
    }
    
    db.save_resume(candidate_data)
    
    return {
        "name": candidate_data["name"],
        "email": candidate_data["email"],
        "domain": domain,
        "experience": experience_years,
        "skills_count": len(skills),
        "skills": skills
    }

# ============================================================================
# ENDPOINT 1A: UPLOAD SINGLE RESUME (For Swagger file picker demo)
# ============================================================================
@app.post("/api/upload-resume", tags=["Resume Processing"])
async def upload_single_resume(file: UploadFile = File(..., description="Upload a single resume file (PDF, DOCX, or TXT)")):
    """
    Upload a single resume file.
    
    This endpoint shows the file picker in Swagger UI.
    - Supports PDF, DOCX, and TXT formats
    - Extracts: name, email, phone, skills, experience, role, domain, seniority
    - Stores in database
    """
    try:
        content = await file.read()
        
        if not content:
            raise HTTPException(status_code=400, detail="Empty file")
        
        result = process_single_resume(content, file.filename)
        
        return {
            "status": "success",
            "message": f"Resume '{file.filename}' processed successfully",
            "candidate": result
        }
    
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        print(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ENDPOINT 1B: UPLOAD MULTIPLE RESUMES
# ============================================================================
@app.post("/api/upload-resumes", tags=["Resume Processing"])
async def upload_resumes(files: List[UploadFile] = File(...)):
    """
    Upload multiple resume files at once.
    
    - Supports PDF, DOCX, and TXT formats
    - Automatically creates database tables
    - Extracts: name, email, phone, skills, experience, role, domain, seniority
    - Returns: processed candidates list
    """
    try:
        if not files or len(files) == 0:
            raise HTTPException(status_code=400, detail="No files provided")
        
        processed = []
        errors = []
        
        for file in files:
            try:
                content = await file.read()
                
                if not content:
                    errors.append(f"{file.filename}: Empty file")
                    continue
                
                result = process_single_resume(content, file.filename)
                processed.append(result)
                
            except ValueError as e:
                errors.append(f"{file.filename}: {str(e)}")
                continue
            except Exception as e:
                errors.append(f"{file.filename}: {str(e)}")
                continue
        
        if not processed:
            error_msg = "No valid resumes could be extracted. " + " | ".join(errors)
            raise HTTPException(status_code=400, detail=error_msg)
        
        return {
            "status": "success",
            "total_uploaded": len(files),
            "processed": len(processed),
            "candidates": processed,
            "errors": errors if errors else []
        }
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ENDPOINT 2: JD PROCESSING (DEMO)
# ============================================================================
@app.post("/api/process-jd", response_model=JDProcessResponse, tags=["JD Processing"])
async def process_jd(request: JDProcessRequest):
    """
    Process job description and extract requirements (DEMO).
    
    Shows how job descriptions are parsed and structured:
    - Extracts job role
    - Identifies domain/field
    - Extracts required skills
    - Extracts preferred skills
    - Determines minimum experience
    """
    try:
        job_desc = request.job_description
        
        # Clean the job description
        if isinstance(job_desc, str):
            job_desc = job_desc.strip()
        
        if not job_desc:
            raise HTTPException(status_code=400, detail="Job description cannot be empty")
        
        # Extract JD profile
        jd_profile = analyzer.extract_jd_profile(job_desc)
        
        return JDProcessResponse(
            role=jd_profile.get("role", "Unknown"),
            domain=jd_profile.get("domain", "General"),
            required_skills=jd_profile.get("required_skills", []),
            preferred_skills=jd_profile.get("preferred_skills", []),
            min_experience=jd_profile.get("min_experience", "Unknown"),
            job_role=request.job_role
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"JD processing error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# ENDPOINT 3: JOB MATCHING & RANKING
# ============================================================================
@app.post("/api/match-candidates", response_model=MatchResponse, tags=["Job Matching"])
async def match_candidates(request: MatchRequest):
    """
    Match candidates with job role and description.
    
    Returns:
    - Ranked candidates by match score
    - AI reasoning for each candidate
    - Strengths and gaps analysis
    - Recommendations
    - Results saved to CSV
    """
    try:
        if not request.job_description or not request.job_description.strip():
            raise HTTPException(status_code=400, detail="Job description cannot be empty")
        
        if not request.job_role or not request.job_role.strip():
            raise HTTPException(status_code=400, detail="Job role cannot be empty")
        
        if not request.candidates or len(request.candidates) == 0:
            raise HTTPException(status_code=400, detail="No candidates provided")
        
        # Extract JD profile
        jd_profile = analyzer.extract_jd_profile(request.job_description)
        
        # Match each candidate
        matches = []
        for candidate in request.candidates:
            try:
                # Get candidate skills
                skills = candidate.get('skills', [])
                if isinstance(skills, str):
                    skills = json.loads(skills) if skills else []
                
                # Create resume text from candidate data
                resume_text = f"""
                Name: {candidate.get('name', '')}
                Email: {candidate.get('email', '')}
                Domain: {candidate.get('domain', '')}
                Experience: {candidate.get('experience', '')} years
                Skills: {', '.join(skills)}
                """
                
                # Process resume with JD
                result = analyzer.process_resume(
                    resume_id=None,
                    resume_text=resume_text,
                    jd_profile=jd_profile,
                    jd_text=request.job_description
                )
                
                if result:
                    result['name'] = candidate.get('name', 'Unknown')
                    result['email'] = candidate.get('email', 'N/A')
                    result['phone'] = candidate.get('phone', 'N/A')
                    result['domain'] = candidate.get('domain', 'General')
                    result['seniority'] = candidate.get('seniority', 'Unknown')
                    result['total_experience_years'] = candidate.get('experience', 'Unknown')
                    matches.append(result)
            except Exception as e:
                print(f"Error matching {candidate.get('name', 'Unknown')}: {str(e)}")
                continue
        
        if not matches:
            raise HTTPException(status_code=400, detail="No valid matches found")
        
        # Rank candidates by match score
        ranked = sorted(matches, key=lambda x: x["match_score"], reverse=True)
        top_candidates = ranked[:20]
        
        # Format response
        candidates_response = []
        for idx, candidate in enumerate(top_candidates, 1):
            candidates_response.append(CandidateResult(
                rank=idx,
                name=candidate['name'],
                email=candidate['email'],
                phone=candidate['phone'],
                match_score=candidate['match_score'],
                skills=candidate['skills'][:15],
                experience=candidate['total_experience_years'],
                domain=candidate['domain'],
                seniority=candidate['seniority'],
                reasoning=candidate['reasoning']
            ))
        
        # Save to CSV
        csv_filename = f"matching_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        db.export_to_csv(top_candidates, jd_profile, csv_filename)
        
        return MatchResponse(
            total_candidates=len(request.candidates),
            matched_candidates=len(matches),
            top_candidates=candidates_response,
            jd_profile=jd_profile,
            timestamp=datetime.now().isoformat()
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"Match error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# HEALTH CHECK
# ============================================================================
@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {"status": "ok", "service": "Resume Analysis Engine"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        app,
        host=os.getenv("API_HOST", "127.0.0.1"),
        port=int(os.getenv("API_PORT", 8000))
    )
