import os
from dotenv import load_dotenv
from flask import Flask,render_template,request,redirect,url_for,flash,jsonify,abort
from flask_login import LoginManager,login_user,logout_user,current_user,login_required
from database import db
from models import User,StudentProfile,Job,SavedJob,Application
from eligibility import evaluate,rank_jobs
from services.sarvam_service import *
load_dotenv();app=Flask(__name__);app.config.update(SECRET_KEY=os.getenv('SECRET_KEY','dev-only-change-me'),SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL','sqlite:///jobfit.db'),SQLALCHEMY_TRACK_MODIFICATIONS=False);db.init_app(app);lm=LoginManager(app);lm.login_view='login'
@lm.user_loader
def user(i):return db.session.get(User,int(i))
def admin(f):
 def w(*a,**k):
  if not current_user.is_admin:abort(403)
  return f(*a,**k)
 w.__name__=f.__name__;return w
@app.route('/')
def home():return render_template('index.html')
@app.route('/register',methods=['GET','POST'])
def register():
 if request.method=='POST':
  if User.query.filter_by(email=request.form['email'].lower()).first():flash('Email is already registered.','error')
  else:
   u=User(email=request.form['email'].lower(),full_name=request.form['full_name']);u.set_password(request.form['password']);db.session.add(u);db.session.commit();login_user(u);return redirect(url_for('profile'))
 return render_template('register.html')
@app.route('/login',methods=['GET','POST'])
def login():
 if request.method=='POST':
  u=User.query.filter_by(email=request.form['email'].lower()).first()
  if u and u.check_password(request.form['password']):login_user(u);return redirect(url_for('dashboard'))
  flash('Invalid login.','error')
 return render_template('login.html')
@app.route('/logout')
@login_required
def logout():logout_user();return redirect('/')
@app.route('/profile',methods=['GET','POST'])
@login_required
def profile():
 p=current_user.profile or StudentProfile(user_id=current_user.id)
 if request.method=='POST':
  for f in ['degree','branch','skills','experience','preferred_location']:setattr(p,f,request.form.get(f,''))
  for f,t in [('graduation_year',int),('active_backlogs',int),('total_backlogs',int),('year_back_count',int),('cgpa',float),('percentage',float)]:setattr(p,f,t(request.form.get(f) or 0))
  p.year_back=request.form.get('year_back')=='Yes';current_user.full_name=request.form.get('full_name',current_user.full_name)
  db.session.add(p);db.session.commit();flash('Profile updated successfully.','success');return redirect('/dashboard')
 return render_template('profile.html',profile=p)
@app.route('/dashboard')
@login_required
def dashboard():
 if not current_user.profile:return redirect('/profile')
 active_jobs=Job.query.filter_by(is_active=True).all();ranked_jobs=rank_jobs(current_user.profile,active_jobs)
 recommendations=[(job,result) for job,result in ranked_jobs if result['eligible']]
 return render_template('dashboard.html',recommendations=recommendations[:5],profile=current_user.profile,eligible_count=len(recommendations),total_jobs=len(active_jobs),saved_count=SavedJob.query.filter_by(student_id=current_user.id).count())
@app.route('/jobs')
@login_required
def jobs():
 q=Job.query.filter_by(is_active=True);term=request.args.get('q','').strip();company=request.args.get('company','').strip();location=request.args.get('location','').strip();experience=request.args.get('experience','').strip()
 if term:q=q.filter(Job.job_title.ilike('%'+term+'%'))
 if company:q=q.filter(Job.company_name.ilike('%'+company+'%'))
 if location:q=q.filter(Job.location.ilike('%'+location+'%'))
 if experience:q=q.filter(Job.minimum_experience==0 if experience.lower()=='fresher' else Job.minimum_experience>0)
 ranked=rank_jobs(current_user.profile,q.all())
 if request.args.get('eligible_only')=='1':ranked=[item for item in ranked if item[1]['eligible']]
 return render_template('jobs.html',ranked=ranked,filters=request.args)
@app.route('/jobs/<int:id>')
@login_required
def job(id):
 j=db.session.get(Job,id) or abort(404);return render_template('job_detail.html',job=j,result=evaluate(current_user.profile,j),saved=SavedJob.query.filter_by(student_id=current_user.id,job_id=id).first())
@app.post('/jobs/<int:id>/save')
@login_required
def save(id):
 s=SavedJob.query.filter_by(student_id=current_user.id,job_id=id).first()
 if s:db.session.delete(s)
 else:db.session.add(SavedJob(student_id=current_user.id,job_id=id))
 db.session.commit();return redirect(request.referrer or '/jobs')
@app.route('/saved-jobs')
@login_required
def saved():
 items=[(item,evaluate(current_user.profile,item.job)) for item in SavedJob.query.filter_by(student_id=current_user.id).all()]
 return render_template('saved_jobs.html',saved=items)
@app.route('/ai-assistant')
@login_required
def assistant():return render_template('ai_assistant.html')
def error(e):return jsonify(error='JobFit AI is temporarily unavailable. Your normal job eligibility features are still working.'),503
@app.post('/api/ai/chat')
@login_required
def chat():
 try:
  jobs=[{'title':j.job_title,'company':j.company_name,'result':r} for j,r in rank_jobs(current_user.profile,Job.query.filter_by(is_active=True).all())[:8]];return jsonify(answer=career_advice_with_sarvam(current_user.profile.context(),jobs,request.json['question'],request.json.get('language','English')))
 except Exception as e:return error(e)
@app.post('/api/jobs/<int:id>/explain')
@login_required
def explain(id):
 try:
  j=db.session.get(Job,id);context={k:getattr(j,k) for k in ('company_name','job_title','description','location','minimum_cgpa','minimum_percentage','maximum_active_backlogs','maximum_total_backlogs','year_back_allowed','allowed_graduation_years','allowed_degrees','allowed_branches','required_skills','preferred_skills')};return jsonify(answer=explain_eligibility_with_sarvam({'student':current_user.profile.context(),'job':context,'result':evaluate(current_user.profile,j)},request.json.get('language','English')))
 except Exception as e:return error(e)
@app.post('/api/jobs/<int:id>/translate')
@login_required
def translate(id):
 job=db.session.get(Job,id)
 if not job: abort(404)
 description=(job.description or '').strip()
 if not description:return jsonify(error='Unable to translate this job description right now. Please try again.'),400
 try:return jsonify(translation=translate_with_sarvam(description,source='en-IN',target='hi-IN'))
 except Exception:return jsonify(error='Unable to translate this job description right now. Please try again.'),503
@app.post('/api/voice/transcribe')
@login_required
def voice():
 try:return jsonify(transcript=speech_to_text_with_sarvam(request.files['audio'].stream,request.files['audio'].filename))
 except Exception as e:return error(e)
@app.route('/admin')
@login_required
@admin
def panel():return render_template('admin/dashboard.html',students=User.query.filter_by(is_admin=False).count(),jobs=Job.query.count(),applications=Application.query.count(),sarvam=health_check())
def populate_job(job,form):
 def number(name,cast,low,high):
  try:value=cast(form.get(name,'0') or 0)
  except ValueError:raise ValueError(f'{name.replace("_"," ").title()} must be a valid number.')
  if not low<=value<=high:raise ValueError(f'{name.replace("_"," ").title()} must be between {low} and {high}.')
  return value
 for name in ('company_name','job_title','description','location','application_url','allowed_degrees','allowed_branches','required_skills'):
  value=form.get(name,'').strip()
  if name in ('company_name','job_title','description') and not value:raise ValueError(f'{name.replace("_"," ").title()} is required.')
  setattr(job,name,value)
 job.minimum_cgpa=number('minimum_cgpa',float,0,10);job.minimum_percentage=number('minimum_percentage',float,0,100);job.maximum_active_backlogs=number('maximum_active_backlogs',int,0,99);job.maximum_total_backlogs=number('maximum_total_backlogs',int,0,99);job.minimum_experience=number('minimum_experience',float,0,50);job.year_back_allowed=form.get('year_back_allowed')=='on';job.is_active=form.get('is_active')=='on';job.employment_type=form.get('employment_type','Full-time').strip()
@app.route('/admin/jobs')
@login_required
@admin
def admin_jobs():return render_template('admin/jobs.html',jobs=Job.query.order_by(Job.created_at.desc()).all())
@app.route('/admin/jobs/new',methods=['GET','POST'])
@login_required
@admin
def admin_new_job():
 if request.method=='POST':
  try:job=Job();populate_job(job,request.form);db.session.add(job);db.session.commit();flash('Job created successfully.','success');return redirect('/admin/jobs')
  except ValueError as exc:flash(str(exc),'error')
 return render_template('admin/job_form.html',job=None)
@app.route('/admin/jobs/<int:id>/edit',methods=['GET','POST'])
@login_required
@admin
def admin_edit_job(id):
 job=db.session.get(Job,id) or abort(404)
 if request.method=='POST':
  try:populate_job(job,request.form);db.session.commit();flash('Job updated successfully.','success');return redirect('/admin/jobs')
  except ValueError as exc:flash(str(exc),'error')
 return render_template('admin/job_form.html',job=job)
@app.post('/admin/jobs/<int:id>/delete')
@login_required
@admin
def admin_deactivate_job(id):
 job=db.session.get(Job,id) or abort(404);job.is_active=False;db.session.commit();flash('Job deactivated.','success');return redirect('/admin/jobs')
# Create database tables when the application starts
with app.app_context():
    db.create_all()


if __name__ == '__main__':
    app.run(debug=True)
