"""Reconstruct comparisons directly from saved trace changes, without candidate verdict imports."""
import ast,hashlib,json
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 for path,expected in json.loads((ROOT/'FREEZE.json').read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==expected,path
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text());records=[json.loads(l)for l in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()];assert len(records)==len(cohort)==128
 assert len({r['id']for r in records})==128
 state_counts=Counter();pairs=Counter();checked_claims=0
 for row,record in zip(cohort,records):
  assert row['id']==record['id'];assert row['code_sha256']==record['code_sha256'];run=record['run'];actual=record['verdict']
  if run['status']!='completed':assert actual=={'final_only':'unresolved','trace_gate':'unresolved','claims':[]};pairs['unresolved / unresolved']+=1;continue
  equality=ast.literal_eval(run['output_literal'])==ast.literal_eval(row['expected_literal']);assert run['final_equal']==equality
  literals={};not_literal=set()
  for event in run['events']:
   assert 0<=event['line']<=len(row['code'].splitlines())
   for key,text in event['changed'].items():
    try:literals.setdefault(key,[]).append(ast.literal_eval(text))
    except (ValueError,SyntaxError):not_literal.add(key)
  reconstructed=[]
  for claim in row['claims']:
   assert row['response'][claim['start']:claim['end']]==claim['text'];target=ast.literal_eval(claim['literal']);name=claim['name'];observed=literals.get(name,[])
   matches=[value for value in observed if value.__class__==target.__class__ and value==target]
   state='trace_match'if matches else'unsupported'if name in not_literal or not observed else'no_trace_match';reconstructed.append({**claim,'state':state});state_counts[state]+=1;checked_claims+=1
  reference='accepted'if equality else'rejected';candidate='rejected'if not equality or any(c['state']=='no_trace_match'for c in reconstructed)else'unresolved'if any(c['state']=='unsupported'for c in reconstructed)else'no_mismatch_observed'
  assert actual=={'final_only':reference,'trace_gate':candidate,'claims':reconstructed};pairs[reference+' / '+candidate]+=1
 summary=json.loads((ROOT/'results/summary.json').read_text());assert summary['claim_counts']==dict(state_counts);assert summary['paired_dispositions']==dict(pairs)
 result={'rows_accounted':128,'checked_claims':checked_claims,'trace_state_reconstruction':'passed','source_span_roundtrip':'passed','frozen_files':'unchanged','independent_code_not_independent_execution_oracle':True}
 (ROOT/'results/independent-check.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
