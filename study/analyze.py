import json,math
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def analyze(records):
 statuses=Counter(r['run']['status']for r in records);pairs=Counter(r['verdict']['final_only']+' / '+r['verdict']['trace_gate']for r in records);claims=Counter(c['state']for r in records for c in r['verdict']['claims']);accepted=[r for r in records if r['verdict']['final_only']=='accepted'];flagged=[r for r in accepted if any(c['state']=='no_trace_match'for c in r['verdict']['claims'])];n=len(accepted);k=len(flagged);z=1.959963984540054
 if n:
  p=k/n;center=(p+z*z/(2*n))/(1+z*z/n);radius=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n);interval=[center-radius,center+radius]
 else:interval=None
 return {'rows':len(records),'statuses':dict(statuses),'paired_dispositions':dict(pairs),'claim_counts':dict(claims),'final_accepted':n,'final_accepted_with_no_trace_match':k,'descriptive_wilson95':interval,'limitations':['Narrow literal-state extraction from a statically supported subset; not all prose.','Match at any observed main-function state does not prove correct timing, causality or whole explanation.','No-match is an annotation-review flag, not independent human adjudication.','No model training or benchmark capability gain tested.']}
if __name__=='__main__':
 records=[json.loads(l)for l in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()];assert len(records)==128
 (ROOT/'results/summary.json').write_text(json.dumps(analyze(records),indent=2)+'\n');print(json.dumps(analyze(records),indent=2))
