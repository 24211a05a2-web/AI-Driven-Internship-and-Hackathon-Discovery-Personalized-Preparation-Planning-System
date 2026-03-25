import os
from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models.user import UserSkill

from services.cv_parser import extract_text_from_pdf, extract_text_from_docx
from services.skill_extractor import extract_skills_with_claude

cv_bp = Blueprint('cv', __name__)

ALLOWED_EXTENSIONS = {'pdf', 'docx'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@cv_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    if request.method == 'POST':
        if 'cv_file' not in request.files:
            flash('No file uploaded.', 'error')
            return redirect(request.url)
            
        file = request.files['cv_file']
        if file.filename == '':
            flash('No selected file.', 'error')
            return redirect(request.url)
            
        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            upload_folder = os.path.join(current_app.root_path, 'static', 'uploads')
            os.makedirs(upload_folder, exist_ok=True)
            filepath = os.path.join(upload_folder, filename)
            file.save(filepath)
            
            # Extract text
            ext = filename.rsplit('.', 1)[1].lower()
            if ext == 'pdf':
                cv_text = extract_text_from_pdf(filepath)
            else:
                cv_text = extract_text_from_docx(filepath)
                
            os.remove(filepath) # Clean up
            
            if not cv_text.strip():
                flash('Could not extract text from document.', 'error')
                return redirect(request.url)
                
            # Use Claude to extract skills
            res = extract_skills_with_claude(cv_text)
            
            # Clear previously extracted CV skills to avoid duplicates 
            # (optional design choice, user can still keep manual ones)
            UserSkill.query.filter_by(user_id=current_user.id, source='cv_extraction').delete()
            
            level = res.get('experience_level', 'beginner')
            extracted_skills = res.get('skills', [])
            
            for skill_name in extracted_skills:
                new_skill = UserSkill(user_id=current_user.id, skill=skill_name, level=level, source='cv_extraction')
                db.session.add(new_skill)
            
            db.session.commit()
            
            flash(f'Successfully extracted {len(extracted_skills)} skills!', 'success')
            if not current_app.config.get('ANTHROPIC_API_KEY') or current_app.config.get('ANTHROPIC_API_KEY') == "your_anthropic_api_key_here":
                flash('Note: Using local fallback for extraction. Add an Anthropic API key for better AI-powered results.', 'info')
            return redirect(url_for('cv.manage_skills'))
            
        flash('Invalid file type. Only PDF and DOCX allowed.', 'error')
        
    return render_template('upload.html')

@cv_bp.route('/skills', methods=['GET', 'POST'])
@login_required
def manage_skills():
    if request.method == 'POST':
        skill_name = request.form.get('skill_name')
        level = request.form.get('level', 'beginner')
        if skill_name:
            new_skill = UserSkill(user_id=current_user.id, skill=skill_name, level=level, source='manual')
            db.session.add(new_skill)
            db.session.commit()
            flash(f"Manual skill '{skill_name}' added.", 'success')
        return redirect(url_for('cv.manage_skills'))
        
    skills = UserSkill.query.filter_by(user_id=current_user.id).all()
    return render_template('skills.html', skills=skills)

@cv_bp.route('/skills/remove/<int:skill_id>', methods=['POST'])
@login_required
def remove_skill(skill_id):
    skill = UserSkill.query.get_or_404(skill_id)
    if skill.user_id == current_user.id:
        db.session.delete(skill)
        db.session.commit()
        flash(f"Skill '{skill.skill}' removed.", 'info')
    return redirect(url_for('cv.manage_skills'))
