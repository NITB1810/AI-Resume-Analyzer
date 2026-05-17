#!/usr/bin/env python3
"""
Test script for unified match-evaluate-rank endpoint
Run this after starting the backend server
"""

import requests
import json
import time

# API Configuration
API_URL = "http://localhost:8000"

def test_unified_endpoint():
    """Test the new unified endpoint"""
    
    print("=" * 80)
    print("Testing Unified Match-Evaluate-Rank Endpoint")
    print("=" * 80)
    
    # Test payload
    payload = {
        "job_role": "Senior Software Engineer",
        "job_title": "Sr. Full Stack Developer",
        "job_description": """
We are looking for an experienced Full Stack Developer with:
- 5+ years of professional experience
- Strong Python backend development skills
- React/TypeScript frontend experience
- Database design with PostgreSQL
- Docker and container orchestration
- RESTful API design
- Agile methodology experience

Responsibilities:
- Design and implement scalable backend systems
- Build responsive user interfaces
- Optimize database performance
- Mentor junior developers
- Participate in code reviews
        """,
        "required_skills": [
            "Python",
            "React",
            "PostgreSQL",
            "Docker",
            "REST APIs",
            "TypeScript"
        ],
        "preferred_skills": [
            "Kubernetes",
            "Redis",
            "GraphQL",
            "AWS"
        ],
        "other_requirements": {
            "clearance_level": "none",
            "travel_required": "10%",
            "location": "Remote or San Francisco",
            "experience_years": "5-10"
        }
    }
    
    try:
        print("\n1. Sending request to /unified-match-evaluate-rank endpoint...")
        print(f"   Payload: {json.dumps(payload, indent=2)[:200]}...")
        
        start_time = time.time()
        response = requests.post(
            f"{API_URL}/unified-match-evaluate-rank",
            json=payload,
            timeout=180
        )
        end_time = time.time()
        
        print(f"   Response Status: {response.status_code}")
        print(f"   Response Time: {end_time - start_time:.2f} seconds")
        
        if response.status_code == 200:
            result = response.json()
            
            print("\n2. ✅ Successfully received response!")
            print(f"\n   Job Posting:")
            print(f"   - Role: {result['job_posting']['job_role']}")
            print(f"   - Title: {result['job_posting']['job_title']}")
            print(f"   - Domain: {result['job_posting']['domain']}")
            print(f"   - Required Skills: {', '.join(result['job_posting']['required_skills'])}")
            
            print(f"\n   Evaluation Results:")
            print(f"   - Total Candidates Evaluated: {result['total_candidates_evaluated']}")
            print(f"   - Top Candidates Returned: {len(result['top_candidates'])}")
            
            if result['top_candidates']:
                print(f"\n   Top 3 Candidates:")
                for i, candidate in enumerate(result['top_candidates'][:3], 1):
                    print(f"\n   #{i}. {candidate['candidate_name']}")
                    print(f"      Email: {candidate['email']}")
                    print(f"      Match Score: {candidate['match_score']:.1f}%")
                    print(f"      Technical: {candidate['technical_score']:.1f}%")
                    print(f"      Experience: {candidate['experience_score']:.1f}%")
                    print(f"      Soft Skills: {candidate['soft_skills_score']:.1f}%")
                    print(f"      Education: {candidate['education_score']:.1f}%")
                    print(f"      Status: {candidate['status']}")
                    
                    skills_match = candidate['skills_match']
                    print(f"      Skills Match: {skills_match['match_percentage']:.0f}%")
                    print(f"        - Matched: {', '.join(skills_match['matched'][:3])}")
                    if skills_match['missing']:
                        print(f"        - Missing: {', '.join(skills_match['missing'][:3])}")
                    
                    print(f"      Strengths:")
                    for strength in candidate['strengths'][:2]:
                        print(f"        - {strength}")
                    
                    if candidate['gaps']:
                        print(f"      Gaps:")
                        for gap in candidate['gaps'][:2]:
                            print(f"        - {gap}")
            
            print("\n" + "=" * 80)
            print("✅ TEST PASSED: Unified endpoint is working correctly!")
            print("=" * 80)
            
            # Save full response to file
            with open("test_response.json", "w") as f:
                json.dump(result, f, indent=2, default=str)
            print("\nFull response saved to test_response.json")
            
        else:
            print(f"\n❌ ERROR: Received status code {response.status_code}")
            print(f"Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the API server")
        print(f"   Make sure the backend is running: python backend/main.py")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

if __name__ == "__main__":
    print("\nNote: Make sure you have:")
    print("1. Started the backend server: python backend/main.py")
    print("2. Uploaded some resumes first (via frontend or API)")
    print("3. Backend API is running on http://localhost:8000")
    print("\nStarting test...\n")
    
    test_unified_endpoint()
