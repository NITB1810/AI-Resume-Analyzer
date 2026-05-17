import streamlit as st
import httpx
import json
import os
from dotenv import load_dotenv
import pandas as pd

load_dotenv()

st.set_page_config(page_title="Resume Analysis Engine", layout="wide")

# Custom CSS
st.markdown("""
<style>
    .section-header {
        border-bottom: 3px solid #667eea;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# Session state
if "candidates_uploaded" not in st.session_state:
    st.session_state.candidates_uploaded = 0
if "match_results" not in st.session_state:
    st.session_state.match_results = None
if "last_uploaded_candidates" not in st.session_state:
    st.session_state.last_uploaded_candidates = []

API_URL = f"http://{os.getenv('API_HOST', '127.0.0.1')}:{os.getenv('API_PORT', '8000')}"

# Header
st.markdown("# AI Resume Analysis Engine")
st.markdown("Intelligent resume screening and job matching system powered by AI")

# Navigation
st.sidebar.markdown("## Navigation")
page = st.sidebar.radio("Select Section", [
    "Upload Resumes",
    "Process Job Description",
    "Match Candidates"
])

# ============================================================================
# SECTION 1: RESUME UPLOAD
# ============================================================================
if page == "Upload Resumes":
    st.markdown("## Resume Upload & Processing")
    st.markdown("---")
    
    st.markdown("### Upload Resume Files")
    st.markdown("Supported formats: **PDF, DOCX, TXT**")
    
    uploaded_files = st.file_uploader(
        "Select resume files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
        key="resume_uploader"
    )
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        if st.button("Process & Store Resumes"):
            if not uploaded_files:
                st.error("Please upload at least one resume")
            else:
                with st.spinner("Processing resumes..."):
                    try:
                        response = httpx.post(
                            f"{API_URL}/api/upload-resumes",
                            files=[(("files", (file.name, file.getvalue(), file.type))) for file in uploaded_files],
                            timeout=120.0
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.candidates_uploaded = result['processed']
                            st.session_state.last_uploaded_candidates = result['candidates']
                            
                            st.success(f"Successfully processed {result['processed']} resumes!")
                            
                            # Display processed candidates
                            st.markdown("### Processed Candidates")
                            for candidate in result['candidates']:
                                with st.expander(f"{candidate['name']} | {candidate['domain']} | {candidate['experience']} yrs", expanded=False):
                                    col_a, col_b, col_c, col_d = st.columns(4)
                                    col_a.metric("Domain", candidate['domain'])
                                    col_b.metric("Experience", f"{candidate['experience']} yrs")
                                    col_c.metric("Email", candidate['email'])
                                    col_d.metric("Skills Count", candidate.get('skills_count', 0))
                                    st.markdown("**Skills Found**")
                                    skills_list = candidate.get('skills', [])
                                    if skills_list:
                                        st.write(", ".join(skills_list))
                                    else:
                                        st.write("No skills extracted")
                                    st.markdown("**Raw JSON**")
                                    st.json(candidate)
                            
                            if result.get('errors'):
                                with st.expander("Errors", expanded=False):
                                    for error in result['errors']:
                                        st.warning(error)
                        else:
                            st.error(f"Error: {response.text}")
                    
                    except Exception as e:
                        st.error(f"Error: {str(e)}")
                        st.info("Make sure backend is running: `python backend/main.py`")
    
    with col2:
        st.metric("Uploaded", st.session_state.candidates_uploaded, label_visibility="collapsed")

# ============================================================================
# SECTION 2: JD PROCESSING
# ============================================================================
elif page == "Process Job Description":
    st.markdown("## Job Description Processing")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        job_role = st.text_input(
            "Job Role",
            placeholder="e.g., Senior Python Developer, Data Scientist"
        )
    
    with col2:
        st.write("")
    
    jd_text = st.text_area(
        "Enter Job Description",
        height=300,
        placeholder="Paste complete job description..."
    )
    
    if st.button("Process JD"):
        if not job_role:
            st.error("Please enter job role")
        elif not jd_text:
            st.error("Please enter job description")
        else:
            with st.spinner("Processing job description..."):
                try:
                    payload = {
                        "job_role": job_role,
                        "job_description": jd_text
                    }
                    
                    response = httpx.post(
                        f"{API_URL}/api/process-jd",
                        json=payload,
                        timeout=30.0
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        
                        st.success("JD Processed Successfully!")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        col1.metric("Job Role", job_role)
                        col2.metric("Domain", result.get('domain', 'N/A'))
                        col3.metric("Min Experience", result.get('min_experience', 'N/A'))
                        col4.metric("Seniority Level", result.get('seniority_level', 'N/A'))
                        
                        st.markdown("---")
                        
                        col_r, col_p = st.columns(2)
                        with col_r:
                            st.markdown("### Required Skills")
                            required = result.get('required_skills', [])
                            if required:
                                for skill in required:
                                    st.write(f"- {skill}")
                            else:
                                st.write("None extracted")
                        with col_p:
                            st.markdown("### Preferred Skills")
                            preferred = result.get('preferred_skills', [])
                            if preferred:
                                for skill in preferred:
                                    st.write(f"- {skill}")
                            else:
                                st.write("None extracted")
                        
                        st.markdown("---")
                        st.markdown("### Processed JD JSON")
                        st.json(result)
                    else:
                        st.error(f"Error: {response.text}")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# ============================================================================
# SECTION 3: JOB MATCHING
# ============================================================================
elif page == "Match Candidates":
    st.markdown("## Job Matching & Ranking")
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        job_role = st.text_input("Job Role", placeholder="e.g., Senior Python Developer")
    
    with col2:
        st.write("")
        st.write("")
    
    job_description = st.text_area(
        "Job Description",
        height=250,
        placeholder="Paste complete job description..."
    )
    
    if st.button("Match & Rank Candidates"):
        if not job_role:
            st.error("Please enter job role")
        elif not job_description:
            st.error("Please enter job description")
        else:
            with st.spinner("Matching candidates..."):
                try:
                    payload = {
                        "job_role": job_role,
                        "job_description": job_description,
                        "candidates": st.session_state.last_uploaded_candidates
                    }
                    
                    response = httpx.post(
                        f"{API_URL}/api/match-candidates",
                        json=payload,
                        timeout=120.0
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.session_state.match_results = result
                        
                        st.success(f"Matched {result['matched_candidates']} candidates!")
                        
                        # Summary
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total Candidates", result['total_candidates'])
                        with col2:
                            st.metric("Matched", result['matched_candidates'])
                        with col3:
                            avg_score = sum(c['match_score'] for c in result['top_candidates']) / len(result['top_candidates'])
                            st.metric("Avg Score", f"{avg_score:.1f}/100")
                        
                        st.markdown("---")
                        st.markdown("### Top Candidates")
                        
                        # Display candidates
                        for candidate in result['top_candidates']:
                            score = candidate['match_score']
                            
                            with st.expander(
                                f"#{candidate['rank']} - {candidate['name']} | Score: {score}/100",
                                expanded=candidate['rank'] <= 3
                            ):
                                col1, col2, col3, col4 = st.columns(4)
                                col1.metric("Score", f"{score}/100")
                                col2.metric("Experience", f"{candidate['experience']} yrs")
                                col3.metric("Seniority", candidate['seniority'])
                                col4.metric("Domain", candidate['domain'])
                                
                                st.markdown("### Contact")
                                st.write(f"Email: {candidate['email']}")
                                st.write(f"Phone: {candidate['phone']}")
                                
                                st.markdown("### Skills")
                                st.write(", ".join(candidate['skills']))
                                
                                st.markdown("### AI Reasoning & Recommendation")
                                reasoning = candidate['reasoning']
                                
                                st.write(reasoning.get('description', ''))
                                
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.write(f"**Skill Match:** {reasoning.get('skill_match', 'N/A')}")
                                    st.write(f"**Experience:** {reasoning.get('experience_match', 'N/A')}")
                                    st.markdown("#### Strengths")
                                    for strength in reasoning.get('strengths', []):
                                        st.write(f"- {strength}")
                                with col2:
                                    st.markdown("#### Area to Improve")
                                    st.write(reasoning.get('area_to_improve', 'N/A'))
                                    st.markdown("#### Gaps")
                                    for gap in reasoning.get('gaps', []):
                                        st.write(f"- {gap}")
                                
                                st.markdown("**Candidate JSON**")
                                st.json(candidate)
                        
                        # Export button
                        st.markdown("---")
                        st.markdown("### Export Results")
                        
                        # Create CSV data
                        csv_data = []
                        for candidate in result['top_candidates']:
                            csv_data.append({
                                "Rank": candidate['rank'],
                                "Name": candidate['name'],
                                "Email": candidate['email'],
                                "Phone": candidate['phone'],
                                "Domain": candidate['domain'],
                                "Seniority": candidate['seniority'],
                                "Experience": candidate['experience'],
                                "Match Score": candidate['match_score'],
                                "Skills": ", ".join(candidate['skills']),
                                "Skill Match": candidate['reasoning'].get('skill_match', ''),
                                "Description": candidate['reasoning'].get('description', ''),
                                "Area to Improve": candidate['reasoning'].get('area_to_improve', ''),
                                "Strengths": " | ".join(candidate['reasoning'].get('strengths', [])),
                                "Gaps": " | ".join(candidate['reasoning'].get('gaps', []))
                            })
                        
                        df = pd.DataFrame(csv_data)
                        csv = df.to_csv(index=False)
                        
                        st.download_button(
                            label="Download CSV",
                            data=csv,
                            file_name=f"matching_results_{job_role.replace(' ', '_')}.csv",
                            mime="text/csv"
                        )
                    else:
                        st.error(f"Error: {response.text}")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 12px;'>
    <p>AI Resume Analysis Engine v1.0 | Powered by Groq LLM Model & Streamlit</p>
    <p>Backend: FastAPI | Frontend: Streamlit | Database: MySQL</p>
</div>
""", unsafe_allow_html=True)
