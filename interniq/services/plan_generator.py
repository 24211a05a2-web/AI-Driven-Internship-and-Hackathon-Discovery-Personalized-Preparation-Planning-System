import anthropic
import json
from flask import current_app

def generate_learning_plan_with_claude(weeks_available, gap_skills, experience_level):
    client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
    
    if weeks_available < 1:
        weeks_available = 1
        
    prompt = f"""Create a week-by-week learning plan.
User has {weeks_available} weeks available.
They need to learn: {gap_skills}.
Their current level: {experience_level}.
For each week provide:
- week_number (integer)
- focus_skill (string)
- topics_to_cover (list of strings)
- daily_hours_needed (float)
- free_resources (list of strings with URLs)
- milestone (string: what they should be able to do by end of week)

Return strictly as a JSON array of objects.
"""
    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2500,
            temperature=0.2,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        content = response.content[0].text.strip()
        if content.startswith("```json"):
            content = content.replace("```json", "", 1)
        if content.startswith("```"):
            content = content.replace("```", "", 1)
        if content.endswith("```"):
            content = content[:-3].strip()
            
        return json.loads(content)
    except Exception as e:
        print(f"Error generating plan: {e}")
        return []
