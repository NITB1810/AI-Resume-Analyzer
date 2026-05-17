import mysql.connector
from mysql.connector import Error
import os
from datetime import datetime
import json
import csv

class DatabaseManager:
    def __init__(self):
        self.config = {
            "host": os.getenv("DB_HOST", "localhost"),
            "user": os.getenv("DB_USER", "root"),
            "password": os.getenv("DB_PASSWORD", ""),
            "database": os.getenv("DB_NAME", "resume_analysis")
        }
        self.connection = None
        self.connect()
    
    def connect(self):
        """Establish database connection."""
        try:
            self.connection = mysql.connector.connect(**self.config)
            print("✓ Database connected successfully")
            return True
        except Error as e:
            print(f"✗ Database connection error: {e}")
            print("  Make sure MySQL is running and credentials are correct in .env")
            return False
    
    def init_database(self):
        """Initialize database schema - creates tables if they don't exist."""
        if not self.connection:
            print("✗ Cannot initialize database: not connected")
            return False
        
        try:
            cursor = self.connection.cursor()
            
            # Create candidates table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS candidates (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255),
                    phone VARCHAR(20),
                    skills JSON,
                    experience_years VARCHAR(50),
                    current_role VARCHAR(255),
                    domain VARCHAR(255),
                    seniority VARCHAR(50),
                    resume_text LONGTEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_domain (domain),
                    INDEX idx_seniority (seniority)
                )
            """)
            
            # Create analysis results table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS analysis_results (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    analysis_id VARCHAR(255) UNIQUE,
                    job_role VARCHAR(255),
                    jd_profile JSON,
                    candidate_id INT,
                    rank INT,
                    match_score INT,
                    reasoning JSON,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (candidate_id) REFERENCES candidates(id) ON DELETE CASCADE,
                    INDEX idx_analysis_id (analysis_id),
                    INDEX idx_match_score (match_score DESC)
                )
            """)
            
            self.connection.commit()
            print("✓ Database schema initialized")
            return True
        except Error as e:
            print(f"✗ Database initialization error: {e}")
            return False
    
    def save_resume(self, candidate_data: dict):
        """Save candidate resume data to database."""
        if not self.connection:
            print("✗ Cannot save resume: database not connected")
            return False
        
        try:
            cursor = self.connection.cursor()
            
            query = """
                INSERT INTO candidates (
                    name, email, phone, skills,
                    experience_years, current_role, domain, seniority, resume_text
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            
            cursor.execute(query, (
                candidate_data["name"],
                candidate_data["email"],
                candidate_data["phone"],
                candidate_data["skills"],
                candidate_data["experience_years"],
                candidate_data["current_role"],
                candidate_data["domain"],
                candidate_data["seniority"],
                candidate_data["resume_text"]
            ))
            
            self.connection.commit()
            return cursor.lastrowid
        except Error as e:
            print(f"✗ Error saving resume: {e}")
            return None
    
    def get_candidate_id(self, name: str, email: str):
        """Get candidate ID by name and email."""
        if not self.connection:
            return None
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT id FROM candidates WHERE name = %s AND email = %s ORDER BY id DESC LIMIT 1", (name, email))
            result = cursor.fetchone()
            return result[0] if result else None
        except Error as e:
            print(f"✗ Error fetching candidate id: {e}")
            return None

    def get_candidates_by_ids(self, ids: list) -> list:
        """Get specific candidates by their IDs."""
        if not self.connection or not ids:
            return []
        try:
            cursor = self.connection.cursor(dictionary=True)
            placeholders = ",".join(["%s"] * len(ids))
            cursor.execute(f"SELECT * FROM candidates WHERE id IN ({placeholders})", ids)
            results = cursor.fetchall()
            for result in results:
                if result.get("skills"):
                    try:
                        result["skills"] = json.loads(result["skills"])
                    except:
                        result["skills"] = []
            return results
        except Error as e:
            print(f"✗ Error retrieving candidates by ids: {e}")
            return []

    def get_all_candidates(self) -> list:
        """Get all candidates from database."""
        if not self.connection:
            print("✗ Cannot retrieve candidates: database not connected")
            return []
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("SELECT * FROM candidates ORDER BY created_at DESC")
            
            results = cursor.fetchall()
            
            # Parse JSON fields
            for result in results:
                if result.get("skills"):
                    try:
                        result["skills"] = json.loads(result["skills"])
                    except:
                        result["skills"] = []
            
            return results
        except Error as e:
            print(f"✗ Error retrieving candidates: {e}")
            return []
    
    def save_analysis_results(self, analysis_id: str, job_role: str, jd_profile: dict, candidates: list):
        """Save analysis results to database."""
        if not self.connection:
            print("✗ Cannot save analysis: database not connected")
            return False
        
        try:
            cursor = self.connection.cursor()
            
            for idx, candidate in enumerate(candidates, 1):
                query = """
                    INSERT INTO analysis_results (
                        analysis_id, job_role, jd_profile, candidate_id, rank, match_score, reasoning
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                """
                
                # Find candidate ID
                cursor.execute("SELECT id FROM candidates WHERE name = %s", (candidate['name'],))
                result = cursor.fetchone()
                candidate_id = result[0] if result else None
                
                if candidate_id:
                    cursor.execute(query, (
                        analysis_id,
                        job_role,
                        json.dumps(jd_profile),
                        candidate_id,
                        idx,
                        candidate['match_score'],
                        json.dumps(candidate['reasoning'])
                    ))
            
            self.connection.commit()
            return True
        except Error as e:
            print(f"✗ Error saving analysis: {e}")
            return False
    
    def export_to_csv(self, candidates: list, jd_profile: dict, filename: str):
        """Export matching results to CSV."""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                fieldnames = [
                    'Rank', 'Name', 'Email', 'Phone', 'Domain', 'Seniority',
                    'Experience', 'Match Score', 'Skills', 'Skill Match',
                    'Strengths', 'Gaps'
                ]
                
                writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
                writer.writeheader()
                
                for idx, candidate in enumerate(candidates, 1):
                    writer.writerow({
                        'Rank': idx,
                        'Name': candidate['name'],
                        'Email': candidate['email'],
                        'Phone': candidate['phone'],
                        'Domain': candidate['domain'],
                        'Seniority': candidate['seniority'],
                        'Experience': candidate['total_experience_years'],
                        'Match Score': candidate['match_score'],
                        'Skills': ', '.join(candidate['skills'][:10]),
                        'Skill Match': candidate['reasoning']['skill_match'],
                        'Strengths': ' | '.join(candidate['reasoning']['strengths']),
                        'Gaps': ' | '.join(candidate['reasoning']['gaps'])
                    })
            
            print(f"✓ Results exported to {filename}")
            return True
        except Exception as e:
            print(f"✗ Error exporting to CSV: {e}")
            return False
    
    def get_total_candidates(self) -> int:
        """Get total number of candidates."""
        if not self.connection:
            return 0
        
        try:
            cursor = self.connection.cursor()
            cursor.execute("SELECT COUNT(*) FROM candidates")
            result = cursor.fetchone()
            return result[0] if result else 0
        except Error as e:
            print(f"✗ Error getting total candidates: {e}")
            return 0
    
    def get_domain_stats(self) -> dict:
        """Get domain distribution statistics."""
        if not self.connection:
            return {}
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT domain, COUNT(*) as count 
                FROM candidates 
                GROUP BY domain
            """)
            
            results = cursor.fetchall()
            return {row['domain']: row['count'] for row in results}
        except Error as e:
            print(f"✗ Error getting domain stats: {e}")
            return {}
    
    def get_seniority_stats(self) -> dict:
        """Get seniority distribution statistics."""
        if not self.connection:
            return {}
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT seniority, COUNT(*) as count 
                FROM candidates 
                GROUP BY seniority
            """)
            
            results = cursor.fetchall()
            return {row['seniority']: row['count'] for row in results}
        except Error as e:
            print(f"✗ Error getting seniority stats: {e}")
            return {}
    
    def get_experience_stats(self) -> dict:
        """Get experience distribution statistics."""
        if not self.connection:
            return {}
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute("""
                SELECT experience_years, COUNT(*) as count 
                FROM candidates 
                WHERE experience_years != 'Unknown'
                GROUP BY experience_years
                ORDER BY CAST(experience_years AS UNSIGNED)
            """)
            
            results = cursor.fetchall()
            return {row['experience_years']: row['count'] for row in results}
        except Error as e:
            print(f"✗ Error getting experience stats: {e}")
            return {}
    
    def close(self):
        """Close database connection."""
        if self.connection:
            self.connection.close()
