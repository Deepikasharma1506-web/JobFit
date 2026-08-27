from app import app
from database import db
from models import User,Job
from datetime import date
jobs=[('DemoTech','Python Developer','Build internal Python services and data tools.','Noida','Python, SQL',7.0),('CodeNova','Software Engineer','Entry level product engineering role.','Bangalore','Python, Java, SQL',7.5),('DataSphere','Data Analyst','Analyse business data and create reports.','Delhi','Python, SQL, Excel',6.5),('CloudWorks','Cloud Support Engineer','Support cloud infrastructure and customers.','Pune','Linux, Python',6.0),('SoftBridge','QA Engineer','Test web applications and report defects.','Hyderabad','Testing, SQL',6.0),('DemoTech','Frontend Intern','Create accessible user interfaces.','Remote','HTML, CSS, JavaScript',6.0),('CodeNova','Java Developer','Develop backend application features.','Chennai','Java, SQL',7.0),('DataSphere','Business Analyst','Translate business needs into reports.','Mumbai','Excel, SQL',6.5),('CloudWorks','DevOps Intern','Assist CI/CD and automation projects.','Bangalore','Linux, Git, Python',7.0),('SoftBridge','Support Associate','Help customers solve technical issues.','Remote','Communication, SQL',5.5)]
with app.app_context():
 db.create_all()
 if not User.query.filter_by(email='admin@jobfit.demo').first():
  u=User(email='admin@jobfit.demo',full_name='JobFit Admin',is_admin=True);u.set_password('ChangeMe123!');db.session.add(u)
 if not Job.query.first():
  for c,t,d,l,s,g in jobs:db.session.add(Job(company_name=c,job_title=t,description=d,location=l,employment_type='Full-time',application_url='https://example.com/demo-job',minimum_cgpa=g,maximum_active_backlogs=0,maximum_total_backlogs=2,year_back_allowed=False,allowed_degrees='B.Tech, B.E., BCA, MCA',allowed_branches='Computer Science, Information Technology',required_skills=s,application_deadline=date(2027,12,31)))
 # Keep the named demo role realistic and repair older seeded data in place.
 # This updates no student records and does not delete any jobs.
 java_job=Job.query.filter_by(company_name='CodeNova',job_title='Java Developer').first()
 if java_job:
  java_job.allowed_degrees='B.Tech, B.E., BCA, MCA'
  java_job.allowed_branches='Computer Science, Information Technology'
  java_job.required_skills='Java, SQL'
  java_job.minimum_cgpa=7.0
  java_job.maximum_active_backlogs=0
  java_job.maximum_total_backlogs=2
  java_job.year_back_allowed=False
 db.session.commit();print('Seeded JobFit. Admin: admin@jobfit.demo / ChangeMe123!')
