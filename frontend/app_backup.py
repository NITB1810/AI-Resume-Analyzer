import streamlit as st
import httpx
import json
import os
from dotenv import load_dotenv
import pandas as pd
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go

load_dotenv()

st.set_page_config(page_title="Resume Analysis Engine", layout="wide", initial_sidebar_state="expanded")

# Custom CSS
st.markdown("""
<style>
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
    }
    .section-header {
        border-bottom: 3px solid #667eea;
        padding-bottom: 10px;
        margin-bottom: 20px;
    }
    .candidate-card {
        background: #f8f9fa;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        margin-bottom: 10px;
    }
    .score-high {
        color: #28a745;
        font-weight: bold;
    }
    .score-medium {
        color: #ffc107;
        font-weight: bold;
    }
    .score-low {
        color: #dc3545;
        font-weight: bold;
    }
</style>
""", unsafe_allow_html=True)

if "extracted_candidates" not in st.session_state:
    st.session_state.extracted_candidates = []
if "match_results" not in st.session_state:
    st.session_state.match_results = None
if "jd_profile" not in st.session_state:
    st.session_state.jd_profile = None

API_URL = f"http://{os.getenv('API_HOST', '127.0.0.1')}:{os.getenv('API_PORT', '8000')}"

# Header
st.markdown("# 🚀 AI Resume Analysis Engine")
st.markdown("Intelligent resume screening and job matching system powered by AI")

# Sidebar Navigation
st.sidebar.markdown("## 📋 Navigation")
page = st.sidebar.radio("Select Section", [
    "📤 Upload & Extract",
    "🔍 Job Matching",
    "📊 Analytics",
    "⚙️ Filters & Export"
])

# ============================================================================
# SECTION 1: UPLOAD & EXTRACT
# ============================================================================
if page == "📤 Upload & Extract":
    st.markdown("## 📤 Resume Upload & Extraction")
    st.markdown("---")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown("### Step 1: Upload Resume Files")
        st.markdown("Supported formats: PDF, DOCX, TXT")
        
        uploaded_files = st.file_uploader(
            "Select resume files",
            type=["pdf", "docx", "txt"],
            accept_multiple_files=True,
            key="resume_uploader"
        )
        
        if st.button("🔄 Process Resumes", use_container_width=True, key="process_btn"):
            if not uploaded_files:
                st.error("❌ Please upload at least one resume")
            else:
                with st.spinner("⏳ Processing resumes..."):
                    try:
                        response = httpx.post(
                            f"{API_URL}/upload-resumes",
                            files=[(("files", (file.name, file.getvalue(), file.type))) for file in uploaded_files],
                            timeout=60.0
                        )
                        
                        if response.status_code == 200:
                            result = response.json()
                            st.session_state.extracted_candidates = result['candidates']
                            
                            st.success(f"✅ Successfully processed {result['extracted']} resumes!")
                            
                            if result.get('errors'):
                                with st.expander("⚠️ Processing Errors"):
                                    for error in result['errors']:
                                        st.warning(error)
                        else:
                            st.error(f"❌ Error: {response.text}")
                    
                    except Exception as e:
                        st.error(f"❌ Error: {str(e)}")
                        st.info("Make sure backend is running: python backend/main.py")
    
    with col2:
        st.markdown("### Summary")
        st.metric("Total Uploaded", len(uploaded_files) if uploaded_files else 0)
        st.metric("Extracted", len(st.session_state.extracted_candidates))
    
    # Display extracted candidates
    if st.session_state.extracted_candidates:
        st.markdown("---")
        st.markdown("### 📋 Extracted Candidates")
        
        # Summary stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Candidates", len(st.session_state.extracted_candidates))
        
        with col2:
            domains = [c['domain'] for c in st.session_state.extracted_candidates]
            st.metric("Unique Domains", len(set(domains)))
        
        with col3:
            avg_skills = sum(len(c['skills']) for c in st.session_state.extracted_candidates) / len(st.session_state.extracted_candidates)
            st.metric("Avg Skills/Candidate", f"{avg_skills:.1f}")
        
        with col4:
            seniorities = [c['seniority'] for c in st.session_state.extracted_candidates]
            st.metric("Seniority Levels", len(set(seniorities)))
        
        st.markdown("---")
        
        # Candidates table
        candidates_data = []
        for idx, candidate in enumerate(st.session_state.extracted_candidates, 1):
            candidates_data.append({
                "No": idx,
                "Name": candidate['name'],
                "Email": candidate['email'],
                "Phone": candidate['phone'],
                "Domain": candidate['domain'],
                "Seniority": candidate['seniority'],
                "Experience": candidate['experience_years'],
                "Skills Count": len(candidate['skills'])
            })
        
        df_candidates = pd.DataFrame(candidates_data)
        st.dataframe(df_candidates, use_container_width=True, hide_index=True)
        
        # Detailed view
        st.markdown("---")
        st.markdown("### 👤 Candidate Details")
        
        selected_candidate = st.selectbox(
            "Select candidate to view details",
            options=range(len(st.session_state.extracted_candidates)),
            format_func=lambda x: st.session_state.extracted_candidates[x]['name']
        )
        
        if selected_candidate is not None:
            candidate = st.session_state.extracted_candidates[selected_candidate]
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("**Email**")
                st.write(candidate['email'])
            
            with col2:
                st.markdown("**Phone**")
                st.write(candidate['phone'])
            
            with col3:
                st.markdown("**Domain**")
                st.write(candidate['domain'])
            
            with col4:
                st.markdown("**Seniority**")
                st.write(candidate['seniority'])
            
            st.markdown("**Current Role**")
            st.write(candidate['current_role'])
            
            st.markdown("**Experience**")
            st.write(f"{candidate['experience_years']} years")
            
            st.markdown("**Skills**")
            skills_text = ", ".join(candidate['skills'][:20])
            if len(candidate['skills']) > 20:
                skills_text += f" +{len(candidate['skills'])-20} more"
            st.write(skills_text)

# ============================================================================
# SECTION 2: JOB MATCHING
# ============================================================================
elif page == "🔍 Job Matching":
    st.markdown("## 🔍 Job Description Matching")
    st.markdown("---")
    
    if not st.session_state.extracted_candidates:
        st.warning("⚠️ Please upload and process resumes first in the 'Upload & Extract' section")
    else:
        st.markdown("### Step 2: Enter Job Description")
        
        jd_text = st.text_area(
            "Paste job description",
            height=250,
            key="jd_input",
            placeholder="Enter complete job description..."
        )
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            if st.button("🎯 Match All Candidates", use_container_width=True, key="match_btn"):
                if not jd_text:
                    st.error("❌ Please enter job description")
                else:
                    with st.spinner("⏳ Matching candidates with JD..."):
                        try:
                            payload = {"job_description": jd_text}
                            
                            response = httpx.post(
                                f"{API_URL}/match-all-candidates",
                                json=payload,
                                timeout=120.0
                            )
                            
                            if response.status_code == 200:
                                result = response.json()
                                st.session_state.match_results = result
                                st.session_state.jd_profile = result['jd_profile']
                                st.success(f"✅ Matched {result['total_processed']} candidates!")
                            else:
                                st.error(f"❌ Error: {response.text}")
                        
                        except Exception as e:
                            st.error(f"❌ Error: {str(e)}")
        
        with col2:
            st.metric("Candidates", len(st.session_state.extracted_candidates))
        
        # Display JD Profile
        if st.session_state.jd_profile:
            st.markdown("---")
            st.markdown("### 📋 Job Description Profile")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("**Role**")
                st.write(st.session_state.jd_profile.get("role", "Unknown"))
            
            with col2:
                st.markdown("**Domain**")
                st.write(st.session_state.jd_profile.get("domain", "General"))
            
            with col3:
                st.markdown("**Min Experience**")
                st.write(st.session_state.jd_profile.get("min_experience", "Unknown"))
            
            st.markdown("**Required Skills**")
            required_skills = st.session_state.jd_profile.get("required_skills", [])
            if required_skills:
                st.write(", ".join(required_skills[:15]))
                if len(required_skills) > 15:
                    st.write(f"*+{len(required_skills)-15} more skills*")
            else:
                st.write("No specific skills extracted")
            
            st.markdown("**Preferred Skills**")
            preferred_skills = st.session_state.jd_profile.get("preferred_skills", [])
            if preferred_skills:
                st.write(", ".join(preferred_skills))
            else:
                st.write("None")

# ============================================================================
# SECTION 3: ANALYTICS
# ============================================================================
elif page == "📊 Analytics":
    st.markdown("## 📊 Analytics Dashboard")
    st.markdown("---")
    
    if not st.session_state.match_results:
        st.warning("⚠️ Please complete job matching first in the 'Job Matching' section")
    else:
        results = st.session_state.match_results
        candidates = [r["candidate"] for r in results["top_candidates"]]
        
        # Summary Metrics
        st.markdown("### 📈 Summary Metrics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Processed", results['total_processed'])
        
        with col2:
            avg_score = sum(c['match_score'] for c in candidates) / len(candidates)
            st.metric("Average Match Score", f"{avg_score:.1f}/100")
        
        with col3:
            high_score = sum(1 for c in candidates if c['match_score'] >= 80)
            st.metric("High Match (80+)", high_score)
        
        with col4:
            st.metric("Top Candidates", len(candidates))
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Match Score Distribution")
            scores = [c['match_score'] for c in candidates]
            fig = go.Figure(data=[go.Histogram(x=scores, nbinsx=10, marker_color='#667eea')])
            fig.update_layout(
                xaxis_title="Match Score",
                yaxis_title="Number of Candidates",
                height=400,
                showlegend=False
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Seniority Distribution")
            seniorities = [c['seniority'] for c in candidates]
            seniority_counts = pd.Series(seniorities).value_counts()
            fig = px.pie(
                values=seniority_counts.values,
                names=seniority_counts.index,
                title="",
                color_discrete_sequence=['#667eea', '#764ba2', '#f093fb', '#4facfe']
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("### Domain Distribution")
            domains = [c['domain'] for c in candidates]
            domain_counts = pd.Series(domains).value_counts()
            fig = px.bar(
                x=domain_counts.index,
                y=domain_counts.values,
                labels={'x': 'Domain', 'y': 'Count'},
                color=domain_counts.values,
                color_continuous_scale='Viridis'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### Experience Distribution")
            experiences = []
            for c in candidates:
                try:
                    exp = int(c['total_experience_years'])
                    experiences.append(exp)
                except:
                    pass
            
            if experiences:
                fig = go.Figure(data=[go.Box(y=experiences, marker_color='#667eea')])
                fig.update_layout(
                    yaxis_title="Years of Experience",
                    height=400,
                    showlegend=False
                )
                st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("---")
        
        # Top Skills Analysis
        st.markdown("### 🎯 Top Skills Among Candidates")
        
        all_skills = {}
        for c in candidates:
            for skill in c['skills'][:10]:
                all_skills[skill] = all_skills.get(skill, 0) + 1
        
        if all_skills:
            top_skills = sorted(all_skills.items(), key=lambda x: x[1], reverse=True)[:15]
            skills_df = pd.DataFrame(top_skills, columns=['Skill', 'Count'])
            
            fig = px.bar(
                skills_df,
                x='Skill',
                y='Count',
                color='Count',
                color_continuous_scale='Blues'
            )
            fig.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig, use_container_width=True)

# ============================================================================
# SECTION 4: FILTERS & EXPORT
# ============================================================================
elif page == "⚙️ Filters & Export":
    st.markdown("## ⚙️ Filters & Export")
    st.markdown("---")
    
    if not st.session_state.match_results:
        st.warning("⚠️ Please complete job matching first in the 'Job Matching' section")
    else:
        results = st.session_state.match_results
        candidates = [r["candidate"] for r in results["top_candidates"]]
        
        st.markdown("### 🔍 Apply Filters")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            min_score = st.slider("Min Match Score", 0, 100, 0)
        
        with col2:
            max_score = st.slider("Max Match Score", 0, 100, 100)
        
        with col3:
            selected_domains = st.multiselect(
                "Domains",
                options=list(set(c['domain'] for c in candidates)),
                default=list(set(c['domain'] for c in candidates))
            )
        
        with col4:
            selected_seniorities = st.multiselect(
                "Seniority Levels",
                options=list(set(c['seniority'] for c in candidates)),
                default=list(set(c['seniority'] for c in candidates))
            )
        
        # Apply filters
        filtered_candidates = [
            c for c in candidates
            if (min_score <= c['match_score'] <= max_score and
                c['domain'] in selected_domains and
                c['seniority'] in selected_seniorities)
        ]
        
        st.markdown("---")
        st.markdown(f"### 📋 Filtered Results ({len(filtered_candidates)} candidates)")
        
        # Display filtered candidates
        for idx, rank_data in enumerate(results["top_candidates"], 1):
            candidate = rank_data["candidate"]
            
            if candidate not in filtered_candidates:
                continue
            
            # Color code based on score
            if candidate['match_score'] >= 80:
                score_color = "🟢"
                score_class = "score-high"
            elif candidate['match_score'] >= 60:
                score_color = "🟡"
                score_class = "score-medium"
            else:
                score_color = "🔴"
                score_class = "score-low"
            
            with st.expander(
                f"{score_color} {candidate['name']} | Score: {candidate['match_score']}/100 | {candidate['domain']}",
                expanded=False
            ):
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.metric("Match Score", f"{candidate['match_score']}/100")
                
                with col2:
                    st.metric("Experience", f"{candidate['total_experience_years']} yrs")
                
                with col3:
                    st.metric("Seniority", candidate['seniority'])
                
                with col4:
                    st.metric("Domain", candidate['domain'])
                
                st.markdown("**Contact**")
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"📧 {candidate['email']}")
                with col2:
                    st.write(f"📱 {candidate['phone']}")
                
                st.markdown("**Skills**")
                skills_text = ", ".join(candidate['skills'][:15])
                if len(candidate['skills']) > 15:
                    skills_text += f" +{len(candidate['skills'])-15} more"
                st.write(skills_text)
                
                st.markdown("**Match Analysis**")
                reasoning = candidate['reasoning']
                col1, col2 = st.columns(2)
                
                with col1:
                    st.write(f"**Skill Match:** {reasoning['skill_match']}")
                    st.write(f"**Experience:** {reasoning['experience_match']}")
                
                with col2:
                    st.write("**Strengths:**")
                    for strength in reasoning['strengths']:
                        st.write(f"✅ {strength}")
                
                st.write("**Gaps:**")
                for gap in reasoning['gaps']:
                    st.write(f"⚠️ {gap}")
        
        st.markdown("---")
        st.markdown("### 📥 Export Results")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Export to CSV
            csv_data = []
            for candidate in filtered_candidates:
                csv_data.append({
                    "Name": candidate['name'],
                    "Email": candidate['email'],
                    "Phone": candidate['phone'],
                    "Domain": candidate['domain'],
                    "Seniority": candidate['seniority'],
                    "Experience": candidate['total_experience_years'],
                    "Match Score": candidate['match_score'],
                    "Skills": ", ".join(candidate['skills'][:10]),
                    "Skill Match": candidate['reasoning']['skill_match'],
                    "Strengths": " | ".join(candidate['reasoning']['strengths']),
                    "Gaps": " | ".join(candidate['reasoning']['gaps'])
                })
            
            df_export = pd.DataFrame(csv_data)
            csv = df_export.to_csv(index=False)
            
            st.download_button(
                label="📊 Download CSV",
                data=csv,
                file_name=f"candidates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv",
                use_container_width=True
            )
        
        with col2:
            # Export to JSON
            json_data = {
                "export_date": datetime.now().isoformat(),
                "total_candidates": len(filtered_candidates),
                "jd_profile": st.session_state.jd_profile,
                "candidates": filtered_candidates
            }
            
            st.download_button(
                label="📄 Download JSON",
                data=json.dumps(json_data, indent=2),
                file_name=f"candidates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json",
                use_container_width=True
            )
        
        with col3:
            # Export to Excel
            try:
                excel_buffer = pd.ExcelWriter(f"candidates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx", engine='openpyxl')
                df_export.to_excel(excel_buffer, sheet_name='Candidates', index=False)
                excel_buffer.close()
                
                with open(f"candidates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx", 'rb') as f:
                    st.download_button(
                        label="📈 Download Excel",
                        data=f.read(),
                        file_name=f"candidates_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
            except:
                st.info("Excel export requires openpyxl library")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 12px;'>
    <p>AI Resume Analysis Engine v1.0 | Powered by Groq AI & Streamlit</p>
</div>
""", unsafe_allow_html=True)
