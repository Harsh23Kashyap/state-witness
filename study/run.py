"""Execute the frozen cohort once; no tuning or automatic retries."""
import hashlib,json,platform,subprocess,sys,time
from pathlib import Path
from verdict import verdict
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
 for path,sha in json.loads((ROOT/'FREEZE.json').read_text()).items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==sha,path
 target=ROOT/'results/first-outcomes.jsonl';assert not target.exists(),'First source outcomes already exist; do not overwrite'
 with target.open('x')as out:
  for row in json.loads((ROOT/'inputs/cohort.json').read_text()):
   try:
    p=subprocess.run([sys.executable,str(ROOT/'study/worker.py')],input=json.dumps(row),text=True,capture_output=True,timeout=5)
    run=json.loads(p.stdout)if p.returncode==0 else{'status':'process_failure','returncode':p.returncode,'stderr':p.stderr[-1000:]}
   except subprocess.TimeoutExpired:run={'status':'process_timeout'}
   record={'id':row['id'],'code_sha256':row['code_sha256'],'run':run,'verdict':verdict(row,run)};out.write(json.dumps(record,allow_nan=False)+'\n');out.flush()
 print('Recorded128 first source executions')
 (ROOT/'results/execution.json').write_text(json.dumps({'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'cohort_sha256':hashlib.sha256((ROOT/'inputs/cohort.json').read_bytes()).hexdigest()},indent=2)+'\n')
