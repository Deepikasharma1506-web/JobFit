from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database import db
class User(UserMixin,db.Model):
 id=db.Column(db.Integer,primary_key=True);email=db.Column(db.String(120),unique=True,nullable=False);full_name=db.Column(db.String(120),nullable=False);password_hash=db.Column(db.String(256),nullable=False);is_admin=db.Column(db.Boolean,default=False);profile=db.relationship('StudentProfile',backref='user',uselist=False)
 def set_password(s,p):s.password_hash=generate_password_hash(p)
 def check_password(s,p):return check_password_hash(s.password_hash,p)
class StudentProfile(db.Model):
 id=db.Column(db.Integer,primary_key=True);user_id=db.Column(db.Integer,db.ForeignKey('user.id'),unique=True);degree=db.Column(db.String(80));branch=db.Column(db.String(100));graduation_year=db.Column(db.Integer);cgpa=db.Column(db.Float);percentage=db.Column(db.Float);active_backlogs=db.Column(db.Integer,default=0);total_backlogs=db.Column(db.Integer,default=0);year_back=db.Column(db.Boolean,default=False);year_back_count=db.Column(db.Integer,default=0);skills=db.Column(db.Text);experience=db.Column(db.String(80));preferred_location=db.Column(db.String(100))
 def context(s):return {k:getattr(s,k) for k in ('degree','branch','graduation_year','cgpa','percentage','active_backlogs','total_backlogs','year_back','year_back_count','skills','experience','preferred_location')}
class Job(db.Model):
 id=db.Column(db.Integer,primary_key=True);company_name=db.Column(db.String(120),nullable=False);job_title=db.Column(db.String(120),nullable=False);description=db.Column(db.Text,nullable=False);location=db.Column(db.String(100));employment_type=db.Column(db.String(50));application_url=db.Column(db.String(500));minimum_cgpa=db.Column(db.Float,default=0);minimum_percentage=db.Column(db.Float,default=0);maximum_active_backlogs=db.Column(db.Integer,default=0);maximum_total_backlogs=db.Column(db.Integer,default=0);year_back_allowed=db.Column(db.Boolean,default=False);minimum_experience=db.Column(db.Float,default=0);allowed_graduation_years=db.Column(db.String(100));allowed_degrees=db.Column(db.String(250));allowed_branches=db.Column(db.String(250));required_skills=db.Column(db.Text);preferred_skills=db.Column(db.Text);application_deadline=db.Column(db.Date);is_active=db.Column(db.Boolean,default=True);created_at=db.Column(db.DateTime,default=datetime.utcnow)
class SavedJob(db.Model):
 id=db.Column(db.Integer,primary_key=True);student_id=db.Column(db.Integer,db.ForeignKey('user.id'));job_id=db.Column(db.Integer,db.ForeignKey('job.id'));job=db.relationship('Job');__table_args__=(db.UniqueConstraint('student_id','job_id'),)
class Application(db.Model):
 id=db.Column(db.Integer,primary_key=True);student_id=db.Column(db.Integer,db.ForeignKey('user.id'));job_id=db.Column(db.Integer,db.ForeignKey('job.id'));status=db.Column(db.String(30),default='Saved');job=db.relationship('Job');__table_args__=(db.UniqueConstraint('student_id','job_id'),)
