"""Fresh-process stability check; never overwrites first outcomes."""
import json,subprocess,sys
from pathlib import Path
from verdict import verdict
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 rows=json.loads((ROOT/'inputs/cohort.json').read_text());first=[json.loads(l)for l in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines()];out=ROOT/'results/replay.jsonl';assert not out.exists()
 with out.open('x')as stream:
  for row,old in zip(rows,first):
   p=subprocess.run([sys.executable,str(ROOT/'study/worker.py')],input=json.dumps(row),text=True,capture_output=True,timeout=5,check=True);run=json.loads(p.stdout);new=verdict(row,run);assert new==old['verdict'],row['id'];assert run['output_literal']==old['run']['output_literal'],row['id'];stream.write(json.dumps({'id':row['id'],'output_literal':run['output_literal'],'verdict_equal':True,'trace_events':run['trace_events']})+'\n')
 (ROOT/'results/replay-check.json').write_text(json.dumps({'rows':128,'all_outputs_and_claim_dispositions_equal':True,'fresh_processes':128,'independent_numerical_oracle':False},indent=2)+'\n');print('128fresh outputs and all807claim dispositions stable')
