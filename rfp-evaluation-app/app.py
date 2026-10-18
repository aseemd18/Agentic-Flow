from __future__ import annotations
import json, os, uuid
from datetime import date, datetime, timezone
from pathlib import Path
import streamlit as st
import pandas as pd
import db
from evaluation import EvaluationError, build_prompt, evaluate_with_llm, extract_pdf_text, validate_result
from ranking import score_and_rank

st.set_page_config(page_title='Agentic RFP Evaluator', page_icon='📑', layout='wide')
db.init_db()
st.title('Agentic RFP Evaluation & Supplier Ranking')
st.caption('Evidence-grounded proposal review with transparent scoring and deterministic peer ranking.')

with st.expander('Evaluation criteria and weights', expanded=True):
    all_criteria=db.get_criteria(active_only=False)
    st.caption('Active criteria weights must total 100%. Changes are saved to SQLite and apply to the next run.')
    edited=st.data_editor(pd.DataFrame(all_criteria), hide_index=True, use_container_width=True,
        disabled=['criterion_id','name','description','max_score'],
        column_config={'weight':st.column_config.NumberColumn('Weight (%)',min_value=0,max_value=100,step=1),'is_active':st.column_config.CheckboxColumn('Active')}, key='criteria_editor')
    active_total=float(edited.loc[edited.is_active,'weight'].sum()) if len(edited) else 0
    c1,c2=st.columns([1,3]); c1.metric('Active weight total',f'{active_total:g}%')
    if c2.button('Save criteria',disabled=abs(active_total-100)>0.01):
        db.save_criteria(edited.to_dict('records')); st.success('Criteria saved.'); st.rerun()
criteria=db.get_criteria()
if not criteria:
    st.error('Activate at least one criterion and set its weight total to 100%.'); st.stop()
if abs(sum(float(c['weight']) for c in criteria)-100)>0.01:
    st.error('Active criterion weights must total 100% before evaluation.'); st.stop()

st.header('Supplier proposals')
uploads=st.file_uploader('Upload one or more supplier proposal PDFs',type=['pdf'],accept_multiple_files=True)
mode=st.radio('Evaluation mode',['LLM evaluation','Synthetic demo scores'],horizontal=True,help='LLM evaluation uses the configured OpenAI-compatible API. Synthetic demo scores are for a repeatable walkthrough using the included fictional proposals.')
from dotenv import load_dotenv
load_dotenv()
try: model=os.getenv('OPENAI_MODEL',st.secrets.get('OPENAI_MODEL','gpt-4o-mini'))
except Exception: model=os.getenv('OPENAI_MODEL','gpt-4o-mini')
try:
    if not os.getenv('OPENAI_API_KEY') and st.secrets.get('OPENAI_API_KEY'): os.environ['OPENAI_API_KEY']=st.secrets['OPENAI_API_KEY']
except Exception: pass
if mode=='LLM evaluation':
    st.caption(f'Model: {model}. Configure OPENAI_API_KEY in your environment or Streamlit secrets.')
metadata=[]
for i,f in enumerate(uploads or []):
    with st.container(border=True):
        st.subheader(f.name)
        a,b,c=st.columns([2,1,1])
        name=a.text_input('Supplier name',value=Path(f.name).stem.replace('_',' ').replace('-',' ').title(),key=f'name_{i}')
        submitted=b.date_input('Submission date',value=date.today(),key=f'date_{i}')
        exp=c.number_input('Historical experience rating (0-10)',min_value=0.,max_value=10.,value=5.,step=.5,key=f'exp_{i}')
        metadata.append((f,name.strip(),submitted.isoformat(),float(exp)))

if uploads:
    st.caption(f'{len(uploads)} proposal(s) selected. Duplicate supplier names are rejected.')
    if st.button('Evaluate suppliers',type='primary'):
        names=[m[1].casefold() for m in metadata]
        errors=[]
        if any(not n for n in names):errors.append('Every supplier needs a name.')
        if len(names)!=len(set(names)):errors.append('Supplier names must be unique within a run.')
        if errors:
            for e in errors:st.error(e)
        else:
            run_id=f"RFP-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8].upper()}"
            created=datetime.now(timezone.utc).isoformat(); suppliers=[]; warnings=[]; failed=[]
            demo={'apex systems':[9,7,6,9,7],'brightpath tech':[6,9,10,4,5],'nexaworks':[8,9,8,8,9],'orbit digital':[7,6,7,7,8]}
            for f,name,submitted,experience in metadata:
                try:
                    text=extract_pdf_text(f.getvalue())
                    if mode=='LLM evaluation':
                        raw=evaluate_with_llm(build_prompt(name,text,criteria),model)
                    else:
                        base=demo.get(name.casefold())
                        if base is None:
                            raise EvaluationError('Synthetic demo mode supports Apex Systems, BrightPath Tech, NexaWorks, and Orbit Digital. Use LLM mode for other suppliers.')
                        demo_scores={'supplier_name':name,'criteria':[],'risks':['Synthetic demonstration scorecard; replace with LLM evaluation for procurement use.'],'overall_summary':'Repeatable classroom demo scorecard, not an actual model judgment.'}
                        for c in criteria:
                            idx=int(c['criterion_id'])-1
                            source={'apex systems':['Modular cloud architecture and standard APIs are specified.','Two phase delivery; moderate 16-week plan.','USD 540,000; premium price with stated assumptions.','SOC 2 Type II, encryption, and audit logging described.','Named support desk and two comparable deployments.'],
                            'brightpath tech':['Core hosted workflow is described; few integration details.','Eight-week launch with weekly milestones.','USD 315,000 lowest bid; optional migration costs excluded.','Encryption at rest mentioned; audit and privacy evidence limited.','Small team with one relevant reference.'],
                            'nexaworks':['Cloud design with documented integration and scale approach.','Detailed 12-week milestones, named staffing, and risk reviews.','USD 420,000 with itemized implementation and support.','ISO 27001 controls, encryption, access reviews, and incident plan.','24/7 support with response targets and three relevant references.'],
                            'orbit digital':['Platform capabilities listed; integration plan remains high level.','Milestones are stated but staffing and dependencies are unclear.','USD 455,000 with a clear annual support line.','Security controls include encryption and annual assessments.','Ten years experience, strong named references, and 24/7 support.']}[name.casefold()]
                            demo_scores['criteria'].append({'criterion_id':int(c['criterion_id']),'score':base[idx],'max_score':c['max_score'],'justification':f'Synthetic demo assessment based on the proposal details. {source}','evidence':source})
                        raw=demo_scores
                    evaluation,ws=validate_result(raw,name,criteria); warnings.extend([f'{name}: {w}' for w in ws])
                    suppliers.append({'supplier_name':name,'submission_date':submitted,'experience_rating':experience,'evaluation':evaluation})
                except Exception as e:failed.append(f'{name or f.name}: {e}')
            if failed:
                st.error('Run stopped because one or more proposals could not be evaluated. No partial run was saved.')
                for e in failed:st.write(f'- {e}')
            elif not suppliers:st.error('No suppliers were evaluated.')
            else:
                ordered=score_and_rank(suppliers,criteria)
                tie='Sort by PPI descending, submission date ascending, experience rating descending, then supplier name ascending (case-insensitive).'
                result={'rfp_run_id':run_id,'created_at':created,'status':'completed','evaluation_mode':mode,'criteria':criteria,'suppliers':ordered,'warnings':warnings,'ranking_rule':tie,'formula_notes':{'absolute_score':'sum((criterion score / maximum score) * criterion weight)','criterion_benchmark':'highest supplier score for that criterion','criterion_gap':'supplier score - benchmark','relative_performance_percent':'supplier score / benchmark * 100; when benchmark is zero, all suppliers receive 100% for that criterion','ppi':'sum(relative performance percent * criterion weight / 100)'}}
                db.persist_run(run_id,created,criteria,ordered,warnings); st.session_state['latest_result']=result; st.success(f'Completed and saved run {run_id}.')

result=st.session_state.get('latest_result')
if result:
    st.divider(); st.header('Leaderboard')
    table=[{'Rank':s['final_rank'],'Supplier':s['supplier_name'],'Absolute score':round(s['absolute_score'],2),'PPI':round(s['ppi'],2),'Submission date':s['submission_date'],'Experience':s['experience_rating']} for s in result['suppliers']]
    st.dataframe(pd.DataFrame(table),hide_index=True,use_container_width=True)
    st.caption(f"Run ID: {result['rfp_run_id']} · {result['evaluation_mode']} · {result['created_at']}")
    st.info(result['ranking_rule'])
    st.header('Detailed scorecards')
    for s in result['suppliers']:
        with st.expander(f"#{s['final_rank']} {s['supplier_name']} — absolute {s['absolute_score']:.2f} / 100 · PPI {s['ppi']:.2f}",expanded=(s['final_rank']==1)):
            st.write(s['evaluation']['overall_summary'])
            rows=[]
            for x in s['criterion_results']:
                rows.append({'Criterion':x['name'],'Score':f"{x['score']:g} / {x['max_score']:g}",'Weight':f"{x['weight']:g}%",'Benchmark':f"{x['benchmark']:g}",'Gap':f"{x['gap']:+g}",'Relative':f"{x['relative_percent']:.1f}%"})
            st.dataframe(pd.DataFrame(rows),hide_index=True,use_container_width=True)
            for x in s['criterion_results']:
                st.markdown(f"**{x['name']}** · {x['score']:g}/{x['max_score']:g} ({x['weight']:g}%)")
                st.write(f"Justification: {x['justification']}")
                st.write(f"Evidence: {x['evidence']}")
            if s['evaluation']['risks']:st.warning('Risks: '+'; '.join(str(x) for x in s['evaluation']['risks']))
    if result['warnings']:
        with st.expander(f"Validation warnings ({len(result['warnings'])})"):
            for w in result['warnings']:st.write(f'- {w}')
    st.download_button('Download complete result as JSON',json.dumps(result,indent=2,ensure_ascii=False),file_name=f"{result['rfp_run_id']}.json",mime='application/json',type='primary')
else:
    st.info('Upload proposals to create a new run. Sample supplier PDFs are in data/sample_proposals/.')
