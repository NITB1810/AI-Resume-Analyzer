import json
import re
from typing import Dict, List, Optional, Tuple
from groq import Groq
import os
from pathlib import Path
import numpy as np

class ResumeAnalyzer:
    def __init__(self):
        api_key = os.getenv("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY environment variable not set")
        
        self.client = Groq(api_key=api_key)
        self.model = os.getenv("GROQ_MODEL", "mixtral-8x7b-32768")
        
        # Load LLM prompt template
        prompt_path = Path(__file__).parent.parent / "config" / "prompt.txt"
        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found at {prompt_path}")
        
        with open(prompt_path, "r") as f:
            self.prompt_template = f.read()
        
        # Common skills database
        self.common_skills = {
            "python", "java", "javascript", "typescript", "c++", "c#", "go", "rust", "ruby", "php",
            "react", "vue", "angular", "node.js", "express", "django", "fastapi", "spring", "flask",
            "sql", "mysql", "postgresql", "mongodb", "redis", "elasticsearch",
            "docker", "kubernetes", "aws", "azure", "gcp", "jenkins", "gitlab", "github",
            "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn", "keras",
            "pandas", "numpy", "matplotlib", "seaborn", "plotly",
            "git", "linux", "windows", "macos", "unix",
            "rest api", "graphql", "microservices", "ci/cd", "devops",
            "html", "css", "sass", "webpack", "babel",
            "agile", "scrum", "jira", "confluence",
            "data analysis", "data science", "analytics", "bi", "power bi", "tableau",
            "etl", "spark", "hadoop", "airflow", "kafka",
            "communication", "leadership", "teamwork", "problem solving",
            "supervised learning", "unsupervised learning", "model building", "model evaluation",
            "model deployment", "data visualization", "artificial intelligence"
        }
        
        # Soft skills database
        self.soft_skills = {
            "communication", "leadership", "teamwork", "problem solving",
            "critical thinking", "collaboration", "time management",
            "project management", "mentoring", "training", "negotiation",
            "adaptability", "creativity", "initiative", "work ethic"
        }
    
    def _call_groq(self, prompt: str, temperature: float = 0.2, max_tokens: int = 300) -> str:
        """Helper to call Groq API with timeout."""
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                temperature=temperature,
                max_tokens=max_tokens,
                timeout=30
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Groq API error: {e}")
            return ""
    
    def _extract_json(self, text: str) -> Optional[Dict]:
        """Safely extract JSON from text."""
        if not text:
            return None
        
        try:
            return json.loads(text)
        except:
            pass
        
        json_start = text.find('{')
        json_end = text.rfind('}') + 1
        
        if json_start == -1 or json_end <= json_start:
            return None
        
        try:
            return json.loads(text[json_start:json_end])
        except:
            return None
    
    def _extract_skills_from_text(self, text: str) -> List[str]:
        """Extract skills from text using regex patterns."""
        skills = set()
        text_lower = text.lower()
        
        for skill in self.common_skills:
            if skill in text_lower:
                skills.add(skill)
        
        return sorted(list(skills))
    
    def _generate_feature_vector(self, text: str) -> Dict:
        """Generate feature vector representation of text using LLM."""
        try:
            # Use LLM to understand key dimensions
            prompt = f"""Analyze this text and rate it on these 10 dimensions (0-1 scale):
1. Technical Depth, 2. Practical Experience, 3. Leadership, 
4. Communication Skills, 5. Problem-Solving, 6. Innovation,
7. Teamwork, 8. Learning Ability, 9. Project Delivery, 10. Domain Expertise

Return ONLY JSON with dimension names as keys and scores as values.

Text: {text[:1000]}"""
            
            response = self._call_groq(prompt, temperature=0.1, max_tokens=200)
            vector_dict = self._extract_json(response) or {}
            
            # Normalize to 768-dim (standard embedding size)
            base_vector = list(vector_dict.values()) if vector_dict else [0.5] * 10
            
            # Expand to 768 dimensions with synthetic features
            expanded_vector = []
            for i in range(768):
                # Use modulo to cycle through base dimensions with slight variations
                base_idx = i % len(base_vector)
                variation = (i % 3) * 0.1 - 0.1  # -0.1 to 0.1
                expanded_vector.append(min(1, max(-1, base_vector[base_idx] + variation)))
            
            # Normalize
            vector_array = np.array(expanded_vector)
            norm = np.linalg.norm(vector_array)
            normalized_vector = (vector_array / (norm + 1e-8)).tolist()
            
            return {
                "vector": normalized_vector[:100],  # Return first 100 for display
                "dimension": 768,
                "normalized": True,
                "base_scores": vector_dict
            }
        except Exception as e:
            print(f"Error generating feature vector: {e}")
            return {
                "vector": [0.0] * 100,
                "dimension": 768,
                "normalized": False,
                "base_scores": {}
            }
    
    def _calculate_similarity_score(self, resume_vector: Dict, jd_vector: Dict) -> float:
        """Calculate cosine similarity between resume and JD vectors."""
        try:
            resume_v = np.array(resume_vector.get("vector", []))
            jd_v = np.array(jd_vector.get("vector", []))
            
            if len(resume_v) == 0 or len(jd_v) == 0:
                return 0.0
            
            # Pad shorter vector
            if len(resume_v) < len(jd_v):
                resume_v = np.pad(resume_v, (0, len(jd_v) - len(resume_v)))
            elif len(jd_v) < len(resume_v):
                jd_v = np.pad(jd_v, (0, len(resume_v) - len(jd_v)))
            
            # Cosine similarity
            similarity = np.dot(resume_v, jd_v) / (np.linalg.norm(resume_v) * np.linalg.norm(jd_v) + 1e-8)
            return float(max(0, min(100, (similarity + 1) * 50)))  # Scale to 0-100
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return 0.0
    
    def extract_jd_profile(self, jd_text: str) -> Dict:
        """Extract structured profile from job description."""
        if not jd_text or not jd_text.strip():
            return {
                "required_skills": [],
                "preferred_skills": [],
                "role": "Unknown",
                "domain": "General",
                "min_experience": "Unknown"
            }
        
        # Extract skills from text directly
        all_skills = self._extract_skills_from_text(jd_text)
        
        # Split into required and preferred
        required_skills = []
        preferred_skills = []
        
        jd_lower = jd_text.lower()
        
        for skill in all_skills:
            # Check if skill appears near "preferred" or "nice-to-have"
            skill_pos = jd_lower.find(skill)
            
            # Look for context around skill
            context_start = max(0, skill_pos - 100)
            context_end = min(len(jd_lower), skill_pos + 100)
            context = jd_lower[context_start:context_end]
            
            if any(word in context for word in ["preferred", "nice-to-have", "optional", "bonus"]):
                preferred_skills.append(skill)
            else:
                required_skills.append(skill)
        
        # Extract role
        role = "Unknown"
        role_patterns = [
            r"(?:position|role|title|job):\s*([^\n]+)",
            r"^([A-Za-z\s]+)\s*(?:position|role|job)",
        ]
        for pattern in role_patterns:
            match = re.search(pattern, jd_text, re.IGNORECASE)
            if match:
                role = match.group(1).strip()
                break
        
        # Extract experience requirement
        min_experience = "Unknown"
        exp_pattern = r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)"
        exp_match = re.search(exp_pattern, jd_text, re.IGNORECASE)
        if exp_match:
            min_experience = exp_match.group(1) + "+ years"
        
        # Infer domain
        domain = self._infer_domain_from_skills(all_skills)
        
        return {
            "required_skills": required_skills[:10],
            "preferred_skills": preferred_skills[:5],
            "role": role,
            "domain": domain,
            "min_experience": min_experience
        }
    
    def _infer_domain_from_skills(self, skills: List[str]) -> str:
        """Infer domain from skills list."""
        skills_lower = [s.lower() for s in skills]
        
        domain_keywords = {
            "Machine Learning": ["machine learning", "ml", "deep learning", "tensorflow", "pytorch", "neural"],
            "Data Science": ["data science", "analytics", "pandas", "numpy"],
            "Software Engineering": ["python", "javascript", "java", "react", "node.js"],
            "DevOps": ["docker", "kubernetes", "aws", "azure", "ci/cd"],
            "Data Engineering": ["spark", "hadoop", "etl", "airflow"],
            "Frontend Development": ["react", "vue", "angular", "html", "css"],
            "Backend Development": ["django", "fastapi", "spring", "api"]
        }
        
        for domain, keywords in domain_keywords.items():
            if any(kw in skills_lower for kw in keywords):
                return domain
        
        return "General"
    
    def process_resume(self, resume_id: str, resume_text: str, 
                      jd_profile: Dict, jd_text: str) -> Optional[Dict]:
        """Process single resume and return structured candidate data."""
        
        if not resume_text.strip():
            return None
        
        # Extract basic info
        candidate_info = self._extract_candidate_info_llm(resume_text)
        
        if not candidate_info.get("name") or candidate_info.get("name") == "Unknown":
            return None
        
        # Extract skills and experience
        skills = self._extract_skills_from_resume(resume_text)
        experience_years = self._extract_experience_years(resume_text)
        current_role = self._extract_current_role_llm(resume_text)
        domain = self._infer_domain(resume_text, skills)
        seniority = self._infer_seniority(experience_years, current_role)
        
        # Calculate match score
        match_score = self._calculate_match_score(
            skills=skills,
            current_role=current_role,
            jd_profile=jd_profile,
            experience_years=experience_years
        )
        
        # Prepare reasoning
        reasoning = self._prepare_reasoning(
            skills=skills,
            experience_years=experience_years,
            jd_profile=jd_profile,
            resume_text=resume_text
        )
        
        return {
            "id": resume_id,
            "name": candidate_info.get("name", "Unknown"),
            "email": candidate_info.get("email", "N/A"),
            "phone": candidate_info.get("phone", "N/A"),
            "skills": skills,
            "total_experience_years": experience_years,
            "current_role": current_role,
            "domain": domain,
            "seniority": seniority,
            "llm_assessment": {
                "problem_solving": "medium",
                "communication": "medium",
                "leadership": "medium"
            },
            "match_score": match_score,
            "reasoning": reasoning
        }
    
    def _extract_candidate_info_llm(self, resume_text: str) -> Dict:
        """Extract name, email, phone."""
        info = {"name": "Unknown", "email": "N/A", "phone": "N/A"}
        
        # Regex for email and phone
        email_pattern = r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
        email_match = re.search(email_pattern, resume_text)
        if email_match:
            info["email"] = email_match.group()
        
        phone_pattern = r"(?:\+\d{1,3}[-.\\s]?)?\(?[0-9]{3}\)?[-.\\s]?[0-9]{3}[-.\\s]?[0-9]{4}"
        phone_match = re.search(phone_pattern, resume_text)
        if phone_match:
            info["phone"] = phone_match.group()
        
        # Extract name from first few lines
        lines = resume_text.split('\n')
        for line in lines[:10]:
            line = line.strip()
            if not line or len(line) < 3 or len(line) > 100:
                continue
            
            if any(x in line.lower() for x in ['resume', 'cv', 'curriculum', 'vitae', 'email', 'phone', 'linkedin', 'github']):
                continue
            
            if sum(c.isdigit() for c in line) > len(line) * 0.3:
                continue
            
            letter_ratio = sum(c.isalpha() or c.isspace() for c in line) / len(line)
            if letter_ratio > 0.75:
                info["name"] = line
                return info
        
        return info
    
    def _extract_skills_from_resume(self, resume_text: str) -> List[str]:
        """Extract skills from resume using both regex and LLM."""
        # First try regex-based extraction
        regex_skills = self._extract_skills_from_text(resume_text)
        
        # Then try LLM extraction
        llm_skills = []
        try:
            prompt = f"""Extract technical and professional skills from this resume.
Return ONLY a JSON list of skills, nothing else.

Resume:
{resume_text[:1500]}"""
            
            text = self._call_groq(prompt, temperature=0.1, max_tokens=200)
            
            json_start = text.find('[')
            json_end = text.rfind(']') + 1
            
            if json_start != -1 and json_end > json_start:
                llm_skills = json.loads(text[json_start:json_end])
                if not isinstance(llm_skills, list):
                    llm_skills = []
        except Exception as e:
            print(f"Error extracting skills with LLM: {e}")
        
        # Combine both and remove duplicates
        all_skills = set(regex_skills)
        all_skills.update([s.lower() for s in llm_skills if isinstance(s, str)])
        
        return sorted(list(all_skills))
    
    def _extract_experience_years(self, resume_text: str) -> str:
        """Extract total years of experience."""
        pattern = r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s+)?(?:experience|exp)"
        matches = re.findall(pattern, resume_text, re.IGNORECASE)
        
        if matches:
            return matches[0]
        return "Unknown"
    
    def _extract_current_role_llm(self, resume_text: str) -> str:
        """Extract current job title using LLM."""
        try:
            prompt = f"""Extract job title. Return title only.
Resume: {resume_text[:800]}"""
            
            role = self._call_groq(prompt, temperature=0.1, max_tokens=30)
            role = role.strip()
            if role and len(role) < 100:
                return role
        except Exception as e:
            print(f"Error extracting role: {e}")
        
        return "Unknown"
    
    def _infer_domain(self, resume_text: str, skills: List[str]) -> str:
        """Infer domain from resume content and skills."""
        text_lower = resume_text.lower()
        
        domains = {
            "Machine Learning": ["machine learning", "ml", "deep learning", "tensorflow", "pytorch"],
            "Data Science": ["data science", "data analyst", "analytics", "pandas", "numpy"],
            "Software Engineering": ["python", "javascript", "java", "react", "node.js"],
            "DevOps": ["docker", "kubernetes", "aws", "azure", "ci/cd"],
            "Data Engineering": ["spark", "hadoop", "etl", "airflow"],
            "Frontend Development": ["react", "vue", "angular", "frontend"],
            "Backend Development": ["django", "fastapi", "spring", "backend"]
        }
        
        for domain, keywords in domains.items():
            for keyword in keywords:
                if keyword in text_lower or any(keyword in str(skill).lower() for skill in skills):
                    return domain
        
        return "General"
    
    def _infer_seniority(self, experience_years: str, current_role: str) -> str:
        """Infer seniority level."""
        try:
            years = int(experience_years)
            if years < 2:
                return "Junior"
            elif years < 5:
                return "Mid-Level"
            elif years < 10:
                return "Senior"
            else:
                return "Principal/Lead"
        except:
            pass
        
        role_lower = current_role.lower()
        if "lead" in role_lower or "principal" in role_lower or "staff" in role_lower:
            return "Senior/Lead"
        elif "junior" in role_lower or "entry" in role_lower:
            return "Junior"
        
        return "Mid-Level"
    
    def _calculate_match_score(self, skills: List[str], current_role: str,
                               jd_profile: Dict, experience_years: str) -> int:
        """Calculate match score based on skills and experience."""
        
        score = 0
        required_skills = jd_profile.get("required_skills", [])
        
        # Skill matching (60%)
        if required_skills:
            matching = sum(1 for req_skill in required_skills 
                          if any(req_skill.lower() in s.lower() or s.lower() in req_skill.lower() 
                                for s in skills))
            skill_score = (matching / len(required_skills)) * 60
            score += skill_score
        else:
            score += 30
        
        # Experience matching (40%)
        try:
            exp_years = int(experience_years)
            min_exp = 3
            if "years" in str(jd_profile.get("min_experience", "")).lower():
                try:
                    min_exp = int(re.search(r"\d+", str(jd_profile.get("min_experience"))).group())
                except:
                    pass
            
            if exp_years >= min_exp:
                score += 40
            else:
                score += (exp_years / min_exp) * 40
        except:
            score += 20
        
        return min(int(score), 100)
    
    def _prepare_reasoning(self, skills: List[str], experience_years: str,
                          jd_profile: Dict, resume_text: str = "") -> Dict:
        """Prepare reasoning for the match score."""
        
        required_skills = jd_profile.get("required_skills", [])
        
        matching_skills = [skill for skill in required_skills 
                          if any(skill.lower() in s.lower() or s.lower() in skill.lower() 
                                for s in skills)]
        missing_skills = [skill for skill in required_skills 
                         if skill not in matching_skills]
        
        strengths = []
        if matching_skills:
            strengths.append(f"Possesses {len(matching_skills)} required skills: {', '.join(matching_skills[:3])}")
        if experience_years != "Unknown":
            try:
                exp = int(experience_years)
                strengths.append(f"Has {exp} years of relevant experience")
            except:
                pass
        if not strengths:
            strengths.append("Candidate has relevant background")
        
        gaps = []
        if missing_skills:
            gaps.append(f"Missing {len(missing_skills)} required skills: {', '.join(missing_skills[:3])}")
        if experience_years == "Unknown":
            gaps.append("Experience level not clearly stated in resume")
        if not gaps:
            gaps.append("No major gaps identified")
        
        # Generate LLM description
        description = ""
        area_to_improve = ""
        try:
            prompt = f"""In 3-4 sentences, evaluate this candidate for the job role.
Candidate skills: {', '.join(skills[:10])}
Experience: {experience_years} years
Required skills: {', '.join(required_skills[:8])}
Matched: {len(matching_skills)}/{len(required_skills)} skills

Return ONLY JSON: {{"description": "3-4 sentence evaluation", "area_to_improve": "one specific skill or area to improve"}}"""
            
            text = self._call_groq(prompt, temperature=0.3, max_tokens=200)
            parsed = self._extract_json(text)
            if parsed:
                description = parsed.get("description", "")
                area_to_improve = parsed.get("area_to_improve", "")
        except Exception as e:
            print(f"Error generating description: {e}")
        
        if not description:
            matched_pct = int((len(matching_skills) / len(required_skills) * 100)) if required_skills else 0
            description = (f"Candidate matches {len(matching_skills)} out of {len(required_skills)} required skills ({matched_pct}%). "
                          f"With {experience_years} years of experience, they bring relevant background to the role. "
                          f"{'Strong technical alignment with job requirements.' if matched_pct >= 60 else 'Some skill gaps exist that may require onboarding support.'}")
        if not area_to_improve:
            area_to_improve = missing_skills[0] if missing_skills else "Advanced system design and architecture"
        
        return {
            "skill_match": f"Matched {len(matching_skills)}/{len(required_skills)} required skills",
            "experience_match": f"{experience_years} years of experience",
            "description": description,
            "area_to_improve": area_to_improve,
            "strengths": strengths,
            "gaps": gaps
        }
    
    def evaluate_candidate(self, candidate_data: Dict, jd_profile: Dict, jd_text: str) -> Dict:
        """Comprehensive evaluation of candidate with detailed scoring and LLM reasoning."""
        
        # Generate feature vectors
        resume_vector = self._generate_feature_vector(candidate_data.get("resume_text", ""))
        jd_vector = self._generate_feature_vector(jd_text)
        
        # Calculate component scores
        technical_score = self._calculate_technical_score(
            candidate_data.get("skills", []),
            jd_profile.get("required_skills", [])
        )
        
        experience_score = self._calculate_experience_score(
            candidate_data.get("experience_years", "0"),
            jd_profile.get("min_experience_years", 0)
        )
        
        soft_skills_score = self._calculate_soft_skills_score(
            candidate_data.get("resume_text", "")
        )
        
        education_score = self._calculate_education_score(
            candidate_data.get("education", [])
        )
        
        similarity_score = self._calculate_similarity_score(resume_vector, jd_vector)
        
        # Calculate overall composite score (weighted average)
        overall_score = (
            technical_score * 0.35 +
            experience_score * 0.25 +
            soft_skills_score * 0.15 +
            education_score * 0.10 +
            similarity_score * 0.15
        )
        
        # Generate LLM reasoning
        llm_reasoning = self._generate_llm_reasoning(
            candidate_data, jd_profile, jd_text,
            technical_score, experience_score, soft_skills_score,
            education_score, similarity_score
        )
        
        # Prepare strengths and gaps
        strengths = self._extract_strengths(
            candidate_data, jd_profile, technical_score, soft_skills_score
        )
        
        gaps = self._extract_gaps(
            candidate_data, jd_profile, technical_score, soft_skills_score
        )
        
        # Recommendations
        recommendations = self._generate_recommendations(
            candidate_data, gaps, overall_score
        )
        
        return {
            "candidate_name": candidate_data.get("name", "Unknown"),
            "candidate_email": candidate_data.get("email", ""),
            "scores": {
                "technical": round(technical_score, 2),
                "experience": round(experience_score, 2),
                "soft_skills": round(soft_skills_score, 2),
                "education": round(education_score, 2),
                "similarity": round(similarity_score, 2),
                "overall_composite": round(overall_score, 2)
            },
            "llm_reasoning": llm_reasoning,
            "strengths": strengths,
            "gaps": gaps,
            "recommendations": recommendations,
            "feature_vector": resume_vector,
            "recommendation_status": self._get_recommendation_status(overall_score),
            "success_probability": min(100, max(0, overall_score))
        }
    
    def _calculate_technical_score(self, candidate_skills: List[str], required_skills: List[str]) -> float:
        """Calculate technical skills match score."""
        if not required_skills:
            return 50.0
        
        matched = 0
        for req_skill in required_skills:
            if any(req_skill.lower() in skill.lower() or skill.lower() in req_skill.lower() 
                   for skill in candidate_skills):
                matched += 1
        
        return (matched / len(required_skills)) * 100
    
    def _calculate_experience_score(self, candidate_years: str, required_years: int) -> float:
        """Calculate experience level match score."""
        try:
            years = int(candidate_years) if candidate_years else 0
        except:
            return 50.0
        
        required = required_years if required_years else 3
        
        if years >= required:
            return 100.0
        elif years >= required * 0.7:
            return 80.0
        elif years >= required * 0.5:
            return 60.0
        elif years > 0:
            return 40.0
        else:
            return 20.0
    
    def _calculate_soft_skills_score(self, resume_text: str) -> float:
        """Calculate soft skills score based on resume content."""
        text_lower = resume_text.lower()
        soft_skills_found = sum(1 for skill in self.soft_skills if skill in text_lower)
        
        # Score based on soft skills mentions (0-100)
        return min(100.0, (soft_skills_found / len(self.soft_skills)) * 100 + 40)
    
    def _calculate_education_score(self, education_data: List) -> float:
        """Calculate education match score."""
        if not education_data:
            return 50.0
        
        score = 50.0
        for edu in education_data:
            degree = str(edu.get("degree", "")).lower() if isinstance(edu, dict) else ""
            # Bachelors/Masters/PhD give different points
            if "master" in degree or "ms" in degree or "m.s." in degree:
                score += 30
            elif "phd" in degree or "doctorate" in degree:
                score += 40
            elif "bachelor" in degree or "b.s." in degree or "b.a." in degree:
                score += 20
            elif "associate" in degree:
                score += 10
        
        return min(100.0, score)
    
    def _generate_llm_reasoning(self, candidate: Dict, jd_profile: Dict, jd_text: str,
                               tech_score: float, exp_score: float, soft_score: float,
                               edu_score: float, sim_score: float) -> str:
        """Generate comprehensive LLM-based reasoning for evaluation."""
        try:
            prompt = f"""Analyze this candidate for the job description and provide a 3-4 paragraph evaluation.
Focus on: technical fit, experience alignment, soft skills, and overall recommendation.

CANDIDATE:
Name: {candidate.get('name')}
Experience: {candidate.get('experience_years')} years
Skills: {', '.join(candidate.get('skills', [])[:15])}
Current Role: {candidate.get('current_role')}

JOB REQUIREMENT:
Role: {jd_profile.get('role')}
Required Skills: {', '.join(jd_profile.get('required_skills', [])[:10])}
Min Experience: {jd_profile.get('min_experience')}

SCORES (Technical: {tech_score:.1f}, Experience: {exp_score:.1f}, Soft Skills: {soft_score:.1f}, Education: {edu_score:.1f}, Similarity: {sim_score:.1f})

Provide concise, professional evaluation. Include specific strengths, gaps, and recommendation."""
            
            reasoning = self._call_groq(prompt, temperature=0.3, max_tokens=400)
            return reasoning if reasoning else "Evaluation pending"
        except Exception as e:
            print(f"Error generating reasoning: {e}")
            return "Technical evaluation provided"
    
    def _extract_strengths(self, candidate: Dict, jd_profile: Dict, tech_score: float, soft_score: float) -> List[str]:
        """Extract candidate strengths."""
        strengths = []
        
        # Technical strengths
        required_skills = jd_profile.get("required_skills", [])
        candidate_skills = candidate.get("skills", [])
        
        matched_skills = [skill for skill in required_skills 
                         if any(skill.lower() in s.lower() or s.lower() in skill.lower() 
                               for s in candidate_skills)]
        
        if matched_skills:
            strengths.append(f"Possesses {len(matched_skills)} required skills including {', '.join(matched_skills[:3])}")
        
        if tech_score >= 80:
            strengths.append("Strong technical expertise aligned with role requirements")
        
        # Experience strength
        try:
            years = int(candidate.get("experience_years", 0))
            if years >= 10:
                strengths.append("Extensive industry experience")
            elif years >= 5:
                strengths.append("Solid professional experience")
        except:
            pass
        
        # Soft skills
        if soft_score >= 70:
            strengths.append("Well-developed soft skills for team collaboration")
        
        # Education
        if candidate.get("education"):
            strengths.append("Relevant educational background")
        
        return strengths[:5] if strengths else ["Qualified candidate with relevant background"]
    
    def _extract_gaps(self, candidate: Dict, jd_profile: Dict, tech_score: float, soft_score: float) -> List[str]:
        """Extract candidate gaps."""
        gaps = []
        
        required_skills = jd_profile.get("required_skills", [])
        candidate_skills = candidate.get("skills", [])
        
        missing_skills = [skill for skill in required_skills 
                         if not any(skill.lower() in s.lower() or s.lower() in skill.lower() 
                                   for s in candidate_skills)]
        
        if missing_skills:
            gaps.append(f"Missing {len(missing_skills)} required skills: {', '.join(missing_skills[:3])}")
        
        if tech_score < 60:
            gaps.append("Technical skill alignment could be improved")
        
        if candidate.get("experience_years") == "Unknown":
            gaps.append("Experience level not clearly documented")
        
        if soft_score < 50:
            gaps.append("Limited evidence of soft skills development")
        
        return gaps[:4] if gaps else ["No significant gaps identified"]
    
    def _generate_recommendations(self, candidate: Dict, gaps: List[str], overall_score: float) -> List[str]:
        """Generate recommendations for hiring."""
        recommendations = []
        
        if overall_score >= 90:
            recommendations.append("Strong candidate - recommend for immediate interview")
            recommendations.append("Prepare technical interview questions on matched skills")
        elif overall_score >= 75:
            recommendations.append("Good fit - recommend for screening interview")
            recommendations.append("Verify claimed experience in phone screening")
        elif overall_score >= 60:
            recommendations.append("Moderate fit - consider for second-round screening")
            recommendations.append("Focus interview on gap areas for skill assessment")
        else:
            recommendations.append("Keep for future opportunities")
            recommendations.append("Recommend skill development plan for future roles")
        
        return recommendations
    
    def _get_recommendation_status(self, score: float) -> str:
        """Get recommendation status based on score."""
        if score >= 90:
            return "HIGHLY_RECOMMENDED"
        elif score >= 75:
            return "RECOMMENDED"
        elif score >= 60:
            return "CONSIDER"
        else:
            return "PASS"
