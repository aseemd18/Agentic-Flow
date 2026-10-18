def score_and_rank(suppliers,criteria):
    if not suppliers:return []
    if abs(sum(float(c['weight']) for c in criteria)-100)>0.01:raise ValueError('Active criteria weights must total 100%.')
    benchmarks={int(c['criterion_id']):max(float(next(x for x in s['evaluation']['criteria'] if int(x['criterion_id'])==int(c['criterion_id']))['score']) for s in suppliers) for c in criteria}
    for s in suppliers:
        scores={int(x['criterion_id']):x for x in s['evaluation']['criteria']}; details=[];absolute=0.;ppi=0.
        for c in criteria:
            x=scores[int(c['criterion_id'])];bench=benchmarks[int(c['criterion_id'])];relative=float(x['score'])/bench*100 if bench>0 else (100. if float(x['score'])==0 else 0.)
            absolute+=float(x['score'])/float(c['max_score'])*float(c['weight']);ppi+=relative*float(c['weight'])/100
            details.append({**x,'benchmark':bench,'gap':float(x['score'])-bench,'relative_percent':relative})
        s['criterion_results']=details;s['absolute_score']=absolute;s['ppi']=ppi
    ordered=sorted(suppliers,key=lambda s:(-s['ppi'],s['submission_date'],-float(s['experience_rating']),s['supplier_name'].casefold()))
    for rank,s in enumerate(ordered,1):s['final_rank']=rank
    return ordered
