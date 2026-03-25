import anthropic
from flask import Blueprint, render_template, request, jsonify, current_app
from flask_login import login_required, current_user
from extensions import db
from models.user import UserSkill, ChatHistory
from models.plan import Plan, PlanWeek
from models.opportunity import Internship

chatbot_bp = Blueprint('chatbot', __name__)

@chatbot_bp.route('/', methods=['GET'])
@login_required
def full_page():
    return render_template('chatbot.html')

@chatbot_bp.route('/history', methods=['GET'])
@login_required
def get_history():
    hist = ChatHistory.query.filter_by(user_id=current_user.id).order_by(ChatHistory.id.desc()).limit(20).all()
    hist.reverse()
    return jsonify([{"role": h.role, "content": h.content} for h in hist])

@chatbot_bp.route('/ask', methods=['POST'])
@login_required
def ask():
    data = request.json
    user_message = data.get('message', '').strip()
    if not user_message:
        return jsonify({"error": "Empty message"}), 400
        
    db.session.add(ChatHistory(user_id=current_user.id, role='user', content=user_message))
    db.session.commit()
    
    # Analyze contextual info for AI
    skills = [s.skill for s in UserSkill.query.filter_by(user_id=current_user.id).all()]
    skills_str = ", ".join(skills) if skills else "No extracted skills yet"
    
    plan = Plan.query.filter_by(user_id=current_user.id).order_by(Plan.id.desc()).first()
    target_str = "No active target"
    plan_str = "No active plan generated yet"
    if plan and plan.target_type == 'internship':
        intern = Internship.query.get(plan.target_id)
        if intern:
            target_str = f"{intern.title} at {intern.company}"
            weeks = PlanWeek.query.filter_by(plan_id=plan.id).all()
            plan_str = f"{len(weeks)} week tailored prep plan"
            
    system_prompt = f"""You are InternIQ's career assistant. You help students prepare for internships and hackathons. 
User's Current Skills: {skills_str}
Active Learning Plan: {plan_str}
Target Opportunity: {target_str}

Please answer all questions about: skill gaps, learning resources, interview tips, resume advice, and project ideas.
Be extremely concise, highly encouraging, and specific. If asked about something unrelated to software engineering, design, or career prep, politely pivot back."""

    # Retrieve memory window (leaving 1 slot for current user msg)
    hist = ChatHistory.query.filter_by(user_id=current_user.id).order_by(ChatHistory.id.desc()).limit(19).all()
    hist.reverse()
    
    messages = []
    for h in hist:
        if h.role in ['user', 'assistant']:
            messages.append({"role": h.role, "content": h.content})
            
    # Append the incoming request if it isn't the very last in memory
    if not messages or messages[-1]["content"] != user_message:
        messages.append({"role": "user", "content": user_message})

    client = anthropic.Anthropic(api_key=current_app.config['ANTHROPIC_API_KEY'])
    try:
        response = client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=500,
            system=system_prompt,
            messages=messages
        )
        ai_text = response.content[0].text
        
        # Save AI response
        db.session.add(ChatHistory(user_id=current_user.id, role='assistant', content=ai_text))
        db.session.commit()
        
        return jsonify({"reply": ai_text})
    except Exception as e:
        print(f"Chatbot error: {e}")
        return jsonify({"reply": "System Error: I am having trouble connecting to my central node. Try again later!"})
