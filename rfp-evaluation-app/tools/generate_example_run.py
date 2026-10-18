from pathlib import Path
import json,sys
root=Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
from db import DEFAULT_CRITERIA
from ranking import score_and_rank
criteria=[{'criterion_id':x[0],'name':x[1],'description':x[2],'weight':x[3],'max_score':x[4],'is_active':x[5]} for x in DEFAULT_CRITERIA]
profiles=[('Apex Systems','2026-10-18',7,[9,7,6,9,7]),('BrightPath Tech','2026-10-18',3,[6,9,10,4,5]),('NexaWorks','2026-10-18',8,[8,9,8,8,9]),('Orbit Digital','2026-10-18',9,[7,6,7,7,8])]
texts={'Apex Systems':['Modular cloud architecture and documented APIs.','Two phase delivery and moderate 16-week schedule.','USD 540,000 first-year estimate with assumptions.','SOC 2 Type II, encryption, and audit logging described.','Named support desk and two comparable deployments.'],'BrightPath Tech':['Hosted workflow with limited integration detail.','Eight-week launch with weekly milestones.','USD 315,000; optional migration costs excluded.','Encryption mentioned; audit and privacy evidence limited.','One relevant reference and small delivery team.'],'NexaWorks':['Cloud design with documented integration and scale approach.','Detailed 12-week milestones, staffing, and risk reviews.','USD 420,000 itemized first-year estimate.','ISO 27001 controls, encryption, and incident plan.','24/7 support with response targets and three references.'],'Orbit Digital':['Platform capabilities listed; integration details remain vague.','14-week milestones; staffing and dependencies unclear.','USD 455,000 with annual support line.','Encryption and annual assessment described.','Ten years experience, named references, and 24/7 option.']}
suppliers=[]
for name,dt,exp,scores in profiles:
    rows=[]
    for c,score,evidence in zip(criteria,scores,texts[name]):rows.append({'criterion_id':c['criterion_id'],'name':c['name'],'score':score,'max_score':c['max_score'],'weight':c['weight'],'justification':f'Synthetic demo assessment. {evidence}','evidence':evidence})
    suppliers.append({'supplier_name':name,'submission_date':dt,'experience_rating':exp,'evaluation':{'supplier_name':name,'criteria':rows,'risks':['Synthetic demonstration result; not an actual model judgment.'],'overall_summary':'Repeatable fictional scorecard for the classroom walkthrough.'}})
ordered=score_and_rank(suppliers,criteria)
result={'rfp_run_id':'RFP-DEMO-20261018','created_at':'2026-10-18T00:00:00+00:00','status':'completed','evaluation_mode':'Synthetic demo scores','criteria':criteria,'suppliers':ordered,'warnings':[],'ranking_rule':'Sort by PPI descending, submission date ascending, experience rating descending, then supplier name ascending (case-insensitive).','formula_notes':{'absolute_score':'sum((criterion score / maximum score) * criterion weight)','criterion_benchmark':'highest supplier score for that criterion','criterion_gap':'supplier score - benchmark','relative_performance_percent':'supplier score / benchmark * 100; when benchmark is zero, all suppliers receive 100% for that criterion','ppi':'sum(relative performance percent * criterion weight / 100)'}}
(root/'data'/'example_run.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8')
print([(x['supplier_name'],round(x['absolute_score'],2),round(x['ppi'],2),x['final_rank']) for x in ordered])
