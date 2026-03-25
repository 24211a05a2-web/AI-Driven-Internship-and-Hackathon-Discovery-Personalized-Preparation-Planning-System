from app import create_app
from extensions import db
from models.opportunity import Internship, Hackathon
import json
from datetime import datetime, timedelta

def seed_db():
    app = create_app()
    with app.app_context():
        # Reset DB models to ensure clean slate
        db.drop_all()
        db.create_all()

        today = datetime.utcnow().date()
        
        # 20 Mock Internships
        internships_data = [
            {"title": "Software Engineering Intern", "company": "Google", "skills": ["Python", "C++", "System Design", "Algorithms"], "days_to_dl": 45, "weeks": 12, "domain": "Backend", "difficulty": "Hard"},
            {"title": "Data Science Intern", "company": "Meta", "skills": ["Python", "SQL", "Machine Learning", "Pandas"], "days_to_dl": 30, "weeks": 10, "domain": "Data", "difficulty": "Hard"},
            {"title": "Frontend Developer Intern", "company": "Vercel", "skills": ["React", "TypeScript", "CSS", "Next.js"], "days_to_dl": 20, "weeks": 8, "domain": "Frontend", "difficulty": "Medium"},
            {"title": "Backend Intern", "company": "Stripe", "skills": ["Ruby", "Go", "API Design", "PostgreSQL"], "days_to_dl": 60, "weeks": 12, "domain": "Backend", "difficulty": "Hard"},
            {"title": "Machine Learning Intern", "company": "OpenAI", "skills": ["PyTorch", "Python", "LLMs", "Deep Learning"], "days_to_dl": 90, "weeks": 16, "domain": "AI", "difficulty": "Very Hard"},
            {"title": "Cloud Engineering Intern", "company": "AWS", "skills": ["AWS", "Python", "Linux", "Networking"], "days_to_dl": 40, "weeks": 12, "domain": "Cloud", "difficulty": "Medium"},
            {"title": "iOS Developer Intern", "company": "Apple", "skills": ["Swift", "iOS", "Objective-C", "UI/UX"], "days_to_dl": 50, "weeks": 12, "domain": "Mobile", "difficulty": "Hard"},
            {"title": "Android Developer Intern", "company": "Google", "skills": ["Kotlin", "Android Studio", "Java", "Mobile UI"], "days_to_dl": 55, "weeks": 12, "domain": "Mobile", "difficulty": "Medium"},
            {"title": "Cybersecurity Intern", "company": "CrowdStrike", "skills": ["Networks", "Python", "Security", "Linux"], "days_to_dl": 25, "weeks": 10, "domain": "Security", "difficulty": "Medium"},
            {"title": "Game Developer Intern", "company": "Epic Games", "skills": ["C++", "Unreal Engine", "3D Math", "Physics"], "days_to_dl": 70, "weeks": 12, "domain": "Gaming", "difficulty": "Hard"},
            {"title": "Full Stack Intern", "company": "Netflix", "skills": ["JavaScript", "Node.js", "React", "AWS"], "days_to_dl": 35, "weeks": 12, "domain": "Full Stack", "difficulty": "Hard"},
            {"title": "DevOps Intern", "company": "Atlassian", "skills": ["Docker", "Kubernetes", "CI/CD", "Python"], "days_to_dl": 45, "weeks": 10, "domain": "DevOps", "difficulty": "Medium"},
            {"title": "UI/UX Design Intern", "company": "Figma", "skills": ["Figma", "Prototyping", "User Research", "CSS"], "days_to_dl": 30, "weeks": 12, "domain": "Design", "difficulty": "Medium"},
            {"title": "Data Engineering Intern", "company": "Snowflake", "skills": ["SQL", "Python", "Spark", "Data Modeling"], "days_to_dl": 50, "weeks": 12, "domain": "Data", "difficulty": "Hard"},
            {"title": "Blockchain Intern", "company": "Coinbase", "skills": ["Solidity", "TypeScript", "Cryptography", "Smart Contracts"], "days_to_dl": 60, "weeks": 10, "domain": "Web3", "difficulty": "Hard"},
            {"title": "Hardware Engineering Intern", "company": "NVIDIA", "skills": ["Verilog", "C", "Computer Architecture", "VHDL"], "days_to_dl": 80, "weeks": 14, "domain": "Hardware", "difficulty": "Very Hard"},
            {"title": "Quantitative Developer Intern", "company": "Jane Street", "skills": ["OCaml", "C++", "Algorithms", "Mathematics"], "days_to_dl": 90, "weeks": 10, "domain": "Finance", "difficulty": "Very Hard"},
            {"title": "Product Management Intern", "company": "Microsoft", "skills": ["Agile", "Data Analysis", "Communication", "Wireframing"], "days_to_dl": 40, "weeks": 12, "domain": "Product", "difficulty": "Medium"},
            {"title": "Site Reliability Intern", "company": "Datadog", "skills": ["Linux", "Python", "Go", "Monitoring"], "days_to_dl": 35, "weeks": 12, "domain": "SRE", "difficulty": "Medium"},
            {"title": "Robotics Intern", "company": "Boston Dynamics", "skills": ["C++", "ROS", "Control Systems", "Computer Vision"], "days_to_dl": 65, "weeks": 16, "domain": "Robotics", "difficulty": "Hard"}
        ]

        for item in internships_data:
            internship = Internship(
                title=item["title"],
                company=item["company"],
                skills_required=json.dumps(item["skills"]),
                deadline=today + timedelta(days=item["days_to_dl"]),
                duration_weeks=item["weeks"],
                domain=item["domain"],
                difficulty=item["difficulty"]
            )
            db.session.add(internship)

        # 10 Mock Hackathons
        hackathons_data = [
            {"name": "Global AI Hackathon", "theme": "Generative AI Solutions", "skills": ["Python", "LLMs", "LangChain"], "days_to_dl": 15, "platform": "Devpost", "prize": "$10,000"},
            {"name": "Web3 Buildathon", "theme": "Decentralized Finance", "skills": ["Solidity", "React", "Web3.js"], "days_to_dl": 25, "platform": "DoraHacks", "prize": "$15,000 + Funding"},
            {"name": "Climate Tech Challenge", "theme": "Sustainability", "skills": ["Data Analysis", "Python", "IoT"], "days_to_dl": 40, "platform": "HackerEarth", "prize": "$5,000"},
            {"name": "FinTech Innovators", "theme": "Future of Banking", "skills": ["Java", "Spring Boot", "REST APIs"], "days_to_dl": 10, "platform": "Devpost", "prize": "$20,000"},
            {"name": "HeathTech Hack", "theme": "Medical Data processing", "skills": ["Python", "Machine Learning", "Pandas"], "days_to_dl": 35, "platform": "HackerEarth", "prize": "$8,000"},
            {"name": "EdTech Solutions", "theme": "Accessible Education", "skills": ["JavaScript", "React", "Node.js"], "days_to_dl": 50, "platform": "Devpost", "prize": "$5,000"},
            {"name": "Space Apps Challenge", "theme": "Space Exploration data", "skills": ["Python", "Data Viz", "Physics"], "days_to_dl": 60, "platform": "NASA", "prize": "NASA Invite"},
            {"name": "Quantum Computing Hack", "theme": "Quantum Algorithms", "skills": ["Qiskit", "Python", "Linear Algebra"], "days_to_dl": 80, "platform": "Devpost", "prize": "$25,000"},
            {"name": "Cyber Defense CTF", "theme": "Security Challenges", "skills": ["Networking", "Linux", "Cryptography"], "days_to_dl": 20, "platform": "CTFTime", "prize": "$3,000"},
            {"name": "AR/VR Creator Jam", "theme": "Immersive Experiences", "skills": ["Unity", "C#", "3D Modeling"], "days_to_dl": 45, "platform": "Itch.io", "prize": "VR Headsets"}
        ]

        for item in hackathons_data:
            hack = Hackathon(
                name=item["name"],
                theme=item["theme"],
                skills_required=json.dumps(item["skills"]),
                date=today + timedelta(days=item["days_to_dl"]),
                platform=item["platform"],
                prize=item["prize"]
            )
            db.session.add(hack)

        db.session.commit()
        print(f"Database seeded successfully with {len(internships_data)} internships and {len(hackathons_data)} hackathons.")

if __name__ == "__main__":
    seed_db()
