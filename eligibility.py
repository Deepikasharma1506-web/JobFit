import re

def skills(value): return {item.strip().lower() for item in re.split(r'[,;/]', value or '') if item.strip()}
def listed(value): return [item.strip() for item in (value or '').split(',') if item.strip()]
def _compact(value): return re.sub(r'[^a-z0-9]+', '', (value or '').lower())

def normalize_degree(value):
    """Canonicalise equivalent degree spellings; job restrictions still apply."""
    compact=_compact(value)
    return {'btech':'btech','bacheloroftechnology':'btech','be':'be','bachelorofengineering':'be','bca':'bca','bachelorofcomputerapplications':'bca','mca':'mca','masterofcomputerapplications':'mca'}.get(compact,compact)

def normalize_branch(value):
    """Canonicalise common CS/IT names without matching unrelated branches."""
    compact=_compact(value)
    return {'computerscience':'computerscience','computerscienceengineering':'computerscience','cse':'computerscience','informationtechnology':'informationtechnology','it':'informationtechnology'}.get(compact,compact)

def _allowed_match(value, allowed_values, normalizer): return normalizer(value) in {normalizer(allowed) for allowed in allowed_values}
def experience_years(value):
    match=re.search(r'\d+(?:\.\d+)?', str(value or ''))
    return float(match.group()) if match else 0.0

def evaluate(p,j):
    fail=[];passed=[];matched=skills(p.skills)&skills(j.required_skills);missing=skills(j.required_skills)-skills(p.skills)
    def rule(ok,msg):(passed if ok else fail).append(msg)
    rule((p.cgpa or 0)>=j.minimum_cgpa,f'Minimum CGPA required: {j.minimum_cgpa}')
    rule((p.percentage or 0)>=j.minimum_percentage,f'Minimum percentage required: {j.minimum_percentage}')
    rule((p.active_backlogs or 0)<=j.maximum_active_backlogs,f'Maximum active backlogs allowed: {j.maximum_active_backlogs}')
    rule((p.total_backlogs or 0)<=j.maximum_total_backlogs,f'Maximum total backlogs allowed: {j.maximum_total_backlogs}')
    rule(not p.year_back or j.year_back_allowed,'This job does not allow candidates with a year back.')
    if (j.minimum_experience or 0)>0:rule(experience_years(p.experience)>=j.minimum_experience,f'Minimum experience required: {j.minimum_experience:g} years')
    years=listed(j.allowed_graduation_years);degrees=listed(j.allowed_degrees);branches=listed(j.allowed_branches)
    if years:rule(str(p.graduation_year).strip() in {year.strip() for year in years},'Graduation year is not eligible for this job.')
    if degrees:rule(_allowed_match(p.degree,degrees,normalize_degree),'Degree is not eligible for this job.')
    if branches:rule(_allowed_match(p.branch,branches,normalize_branch),'Branch is not eligible for this job.')
    if missing:fail.extend(f'Required skill missing: {item.title()}' for item in sorted(missing))
    score=min(100,round(20*((p.cgpa or 0)>=j.minimum_cgpa)+15*(not years or str(p.graduation_year).strip() in {year.strip() for year in years})+15*(not branches or _allowed_match(p.branch,branches,normalize_branch))+15*((p.active_backlogs or 0)<=j.maximum_active_backlogs and (not p.year_back or j.year_back_allowed))+25*(len(matched)/max(1,len(skills(j.required_skills))))+10))
    return {'eligible':not fail,'match_score':score,'passed_rules':passed,'failed_rules':fail,'matched_skills':sorted(item.title() for item in matched),'missing_skills':sorted(item.title() for item in missing),'reasons':fail or ['You meet the deterministic JobFit requirements.']}

def rank_jobs(p,jobs):return sorted([(j,evaluate(p,j)) for j in jobs],key=lambda item:(item[1]['eligible'],item[1]['match_score'],len(item[1]['matched_skills'])),reverse=True)
