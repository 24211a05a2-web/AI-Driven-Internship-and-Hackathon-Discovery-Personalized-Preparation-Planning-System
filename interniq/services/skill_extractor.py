import anthropic
import json
import re
from flask import current_app

# Comprehensive list of common technical skills based on seed data and industry standards
COMMON_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "C++", "C#", "Ruby", "Go", "Rust", "Swift", "Kotlin", "PHP",
    "React", "Angular", "Vue", "Next.js", "Django", "Flask", "Spring Boot", "Node.js", "Express", "Ruby on Rails",
    "SQL", "PostgreSQL", "MySQL", "MongoDB", "Redis", "Firebase", "SQLite", "Oracle",
    "AWS", "Azure", "GCP", "Docker", "Kubernetes", "CI/CD", "Linux", "Networking", "Security",
    "Machine Learning", "Deep Learning", "Data Analysis", "Pandas", "NumPy", "PyTorch", "TensorFlow", "Scikit-Learn",
    "HTML", "CSS", "Sass", "Tailwind", "Figma", "UI/UX", "System Design", "Algorithms", "Git", "Agile",
    "Unit Testing", "API Design", "REST APIs", "GraphQL", "DevOps", "Cybersecurity", "Blockchain", "Solidity"
]

def local_skill_extraction(text):
    """
    Fallback method to extract skills using simple keyword matching.
    """
    found_skills = []
    text_lower = text.lower()
    
    # Simple word boundary matching to avoid partial matches (e.g., "Go" in "Google")
    for skill in COMMON_SKILLS:
        pattern = r'\b' + re.escape(skill.lower()) + r'\b'
        if re.search(pattern, text_lower):
            found_skills.append(skill)
            
    # Heuristic for experience level based on keywords and years of experience
    experience_level = "beginner"
    
    # Look for "X years" pattern
    years_match = re.search(r'(\d+)\+?\s*years?', text_lower)
    if years_match:
        years = int(years_match.group(1))
        if years >= 5:
            experience_level = "advanced"
        elif years >= 2:
            experience_level = "intermediate"
            
    # Other keyword-based adjustments
    if experience_level != "advanced":
        if any(word in text_lower for word in ["senior", "lead", "architect", "expert", "specialist"]):
            experience_level = "advanced"
        elif experience_level == "beginner" and any(word in text_lower for word in ["intermediate", "proficient", "knowledgeable"]):
            experience_level = "intermediate"
        
    return {
        "skills": found_skills,
        "experience_level": experience_level,
        "domains": []  # Simplified for local extraction
    }

def extract_skills_with_claude(cv_text):
    api_key = current_app.config.get('ANTHROPIC_API_KEY')
    
    # Check if API key is missing or placeholder
    if not api_key or api_key == "your_anthropic_api_key_here":
        print("Using local fallback for skill extraction (No valid API key found).")
        return local_skill_extraction(cv_text)

    client = anthropic.Anthropic(api_key=api_key)
    prompt = f"""Extract all technical skills, programming languages, frameworks, tools, and soft skills from this CV text. 
Return as strictly valid JSON exactly matching the following format with no markdown formatting or extra text: 
{{
  "skills": ["skill1", "skill2"],
  "experience_level": "beginner", 
  "domains": ["domain1", "domain2"]
}}
Use "beginner", "intermediate", or "advanced" for experience_level based on overall tone.

CV Text:
{cv_text}"""
    
    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1000,
            temperature=0,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        
        content = response.content[0].text.strip()
        # Clean markdown code blocks if present
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.startswith("```"):
            content = content.replace("```", "", 1)
        if content.endswith("```"):
            content = content[:-3].strip()
            
        return json.loads(content)
    except Exception as e:
        print(f"Error extracting skills with Claude: {e}")
        print("Falling back to local skill extraction.")
        return local_skill_extraction(cv_text)
