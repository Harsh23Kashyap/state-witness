"""Project immutable saved study evidence; no source execution."""
import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 for seal in ['FREEZE.json','FIRST_RESULTS_SEAL.json']:
  for path,digest in json.loads((ROOT/seal).read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
 cohort=json.loads((ROOT/'inputs/cohort.json').read_text());outcomes={r['id']:r for r in (json.loads(l)for l in (ROOT/'results/first-outcomes.jsonl').read_text().splitlines())}
 records=[{**row,'result':outcomes[row['id']]}for row in cohort]
 evidence={'cases':records,'summary':json.loads((ROOT/'results/summary.json').read_text()),'intake':json.loads((ROOT/'inputs/intake.json').read_text()),'execution':json.loads((ROOT/'results/execution.json').read_text()),'source_revision':'7f328668db983ff1d52deec102f65c4ca117e094','protocol_commit':'903ad1d','source_file_sha256':'69c5ba87b1f02424270aa427a4f3185f7a4f82af8682a942b5056d7d6876a3ec','scope':'Literal-state review on selected released explanations. Matching an observed value does not certify reasoning, timing, or causality. No model training or capability gain tested.'}
 (ROOT/'website/evidence.json').write_text(json.dumps(evidence,separators=(',',':'),ensure_ascii=False)+'\n');print(len(records),'source-bound review records')
