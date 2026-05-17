# Database Schema & Backend Updates - Summary

## ✅ Issues Fixed

### 1. **MySQL Workbench FK Relationship Lines Issue**
**Problem:** Foreign key relationships were not showing as lines in the ER diagram.

**Solution:** Added explicit CONSTRAINT names to all foreign key definitions in `schema.sql`:
- `fk_jd_user` - job_descriptions → users
- `fk_resume_user` - resume_dataset → users  
- `fk_candidate_resume` - candidate_profiles → resume_dataset
- `fk_eval_jd` - evaluation_results → job_descriptions
- `fk_eval_candidate` - evaluation_results → candidate_profiles
- `fk_eval_user` - evaluation_results → users
- `fk_shortlist_jd` - ranked_shortlist → job_descriptions
- `fk_shortlist_candidate` - ranked_shortlist → candidate_profiles
- `fk_shortlist_eval` - ranked_shortlist → evaluation_results
- `fk_shortlist_user` - ranked_shortlist → users

**To see the lines in MySQL Workbench:**
1. Open your schema file
2. Go to File → New EER Diagram
3. Create EER Diagram from Catalog
4. The relationship lines should now be visible with proper foreign key constraints

---

### 2. **Added Job Role Field to Database**
**New Field:** `job_role VARCHAR(255) NOT NULL` in `job_descriptions` table

**Purpose:** Store the job role name separately for better organization and querying
- Example: "Senior Software Engineer", "Product Manager", "Data Scientist"
- Indexed for fast lookup: `INDEX idx_job_role (job_role)`

**Updated Schema Fields in job_descriptions:**
```sql
job_role VARCHAR(255) NOT NULL              -- NEW: Job role name
job_title VARCHAR(255) NOT NULL             -- Job title (can be multiple)
required_skills JSON NOT NULL               -- EXISTING: Changed format
preferred_skills JSON                       -- EXISTING: Changed format
other_requirements JSON                     -- NEW: For storing additional requirements
```

---

### 3. **Optimized Endpoints - Eliminated Redundancy**
**Problem:** Job description was being re-processed in multiple endpoints:
- `/process-jd` → extracts profile
- `/evaluate` → extracts profile again
- `/rank` → extracts profile again
- `/match-all-candidates` → extracts profile again

**Solution:** Created new database-backed endpoints that eliminate redundant processing:

#### **New Endpoints:**

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/create-job-posting` | POST | Store job posting in database with job_role, required_skills, etc. |
| `/job-posting/{id}` | GET | Retrieve stored job posting |
| `/job-postings` | GET | List all job postings |
| `/evaluate-v2` | POST | Evaluate candidate against stored job posting (no re-processing) |
| `/rank-v2` | POST | Rank candidates against stored job posting (no re-processing) |

#### **Usage Flow - OLD vs NEW:**

**OLD (Redundant):**
```
1. Upload resumes → /upload-resumes
2. Enter JD → /process-jd (processes JD)
3. Evaluate → /evaluate (processes JD again)
4. Rank → /rank (processes JD again)
```

**NEW (Optimized):**
```
1. Upload resumes → /upload-resumes
2. Create job posting → /create-job-posting (processes once, stores in DB)
3. Evaluate → /evaluate-v2?job_posting_id=5 (no re-processing)
4. Rank → /rank-v2?job_posting_id=5 (no re-processing)
```

---

## 📋 Endpoint Details

### **Create Job Posting**
```bash
POST /create-job-posting
Content-Type: application/json

{
  "job_role": "Senior Software Engineer",
  "job_title": "Sr. Full Stack Developer",
  "description": "Full job description text...",
  "required_skills": ["Python", "React", "PostgreSQL"],
  "preferred_skills": ["Docker", "Kubernetes"],
  "other_requirements": {
    "clearance": "none",
    "travel": "10%"
  },
  "min_experience_years": 3,
  "max_experience_years": 7,
  "experience_level": "senior",
  "department": "Engineering",
  "location": "San Francisco, CA",
  "employment_type": "full_time"
}

Response:
{
  "id": 5,
  "job_role": "Senior Software Engineer",
  "job_title": "Sr. Full Stack Developer",
  "domain": "Software Engineering",
  "created_at": "2024-04-25T10:30:00"
}
```

### **Get Job Posting**
```bash
GET /job-posting/5

Response:
{
  "id": 5,
  "job_role": "Senior Software Engineer",
  "job_title": "Sr. Full Stack Developer",
  "description": "Full description...",
  "required_skills": ["Python", "React", "PostgreSQL"],
  "preferred_skills": ["Docker", "Kubernetes"],
  "other_requirements": {...},
  "created_at": "2024-04-25T10:30:00"
}
```

### **Evaluate with Job Posting ID**
```bash
POST /evaluate-v2
Content-Type: application/json

{
  "candidate_id": "candidate_0_0",
  "job_posting_id": 5
}

Response:
{
  "candidate_name": "John Doe",
  "scores": {...},
  "strengths": [...],
  "gaps": [...],
  "llm_reasoning": "...",
  "recommendations": [...]
}
```

### **Rank Candidates**
```bash
POST /rank-v2
Content-Type: application/json

{
  "candidates": [
    {"id": "candidate_0_0"},
    {"id": "candidate_0_1"}
  ],
  "job_posting_id": 5
}

Response:
{
  "total_candidates": 2,
  "rankings": [
    {"rank": 1, "candidate_name": "...", "overall_score": 92},
    {"rank": 2, "candidate_name": "...", "overall_score": 78}
  ]
}
```

---

## 🔄 Migration Guide

### For Existing Frontend/Users:
- **Old endpoints still work** - `/evaluate` and `/rank` still accept `job_description` parameter
- **New workflow recommended:**
  1. Create job posting once with `/create-job-posting`
  2. Use job_posting_id for all subsequent operations
  3. Better performance, better data organization

### Database Changes:
Run the updated `schema.sql` file to apply:
- Explicit CONSTRAINT names
- New `job_role` field
- New `other_requirements` JSON field
- Indexes on `job_role`

```bash
mysql -u root -p resume_analysis < database/schema.sql
```

---

## 📊 Benefits

✅ **Better Organized Data** - Job postings stored in database, not ephemeral  
✅ **Improved Performance** - No repeated job description processing  
✅ **Cleaner Architecture** - Separation of concerns (storage vs processing)  
✅ **Better ER Diagram** - Explicit constraint names for visibility in MySQL Workbench  
✅ **Scalability** - Easy to add more features (archiving, templates, etc.)  
✅ **Backward Compatible** - Old endpoints still work

---

## 🔗 Database Relationships (Now Visible in MySQL Workbench)

```
users (1) ──┬→ (M) job_descriptions
            ├→ (M) resume_dataset
            └→ (M) evaluation_results
            
job_descriptions (1) ──┬→ (M) evaluation_results
                       └→ (M) ranked_shortlist

resume_dataset (1) ──→ (1) candidate_profiles

candidate_profiles (1) ──┬→ (M) evaluation_results
                        └→ (M) ranked_shortlist

evaluation_results (1) ──→ (M) ranked_shortlist
```

---

**All changes have been implemented. Run the updated schema.sql and test the new endpoints!**
