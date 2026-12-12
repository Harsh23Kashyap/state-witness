"""Static intake only. This module never executes released programs."""
import ast
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ALLOWED_CALLS={'len','range','enumerate','zip','sorted','set','list','tuple','dict','str','int','float','bool','sum','min','max','abs','round','reversed','all','any','isinstance'}
ALLOWED_METHODS={'append','extend','insert','pop','remove','reverse','sort','count','index','get','keys','values','items','setdefault','update','copy','clear','startswith','endswith','lower','upper','strip','lstrip','rstrip','split','join','replace','find','rfind','isdigit','isalpha','isalnum','capitalize','title'}
FORBIDDEN=(ast.ClassDef,ast.AsyncFunctionDef,ast.Await,ast.Yield,ast.YieldFrom,ast.Global,ast.Nonlocal,ast.With,ast.AsyncWith,ast.Try,ast.Raise,ast.Delete,ast.NamedExpr,ast.Lambda,ast.Import)
def digest(body):return hashlib.sha256(body.encode()).hexdigest()
def literal(text):
 try:
  value=ast.literal_eval(text)
  json.dumps(value,allow_nan=False)
  if isinstance(value,(bytes,complex,set)):raise ValueError('unsupported literal')
  return value
 except (ValueError,SyntaxError,TypeError):raise ValueError('unsupported literal')
def claims(response,local_names):
 section=re.search(r'###\s*Execution Simulation[^\n]*\n',response,re.I)
 if not section:return []
 end=response.find('[/MONOLOGUE]',section.end());end=len(response) if end<0 else end
 # Only an explicit named assignment or named becomes/is-now relation inside a code span.
 patterns=[r'`(?P<name>[A-Za-z][A-Za-z0-9_]*)\s*=\s*(?P<value>[^`\n]+)`',r'`(?P<name>[A-Za-z][A-Za-z0-9_]*)`\s+(?:becomes|is now|is updated to|is initialized to)\s+`(?P<value>[^`\n]+)`']
 out=[]
 for pattern in patterns:
  for match in re.finditer(pattern,response[section.end():end],re.I):
   if match['name'] not in local_names:continue
   try:value=literal(match['value'])
   except ValueError:continue
   start=section.end()+match.start();stop=section.end()+match.end()
   out.append({'name':match['name'],'literal':repr(value),'value':value,'start':start,'end':stop,'text':response[start:stop]})
 return sorted(out,key=lambda c:c['start'])
def parse(row):
 raw=row['fwd_mnl'];raw=re.sub(r'^\s*\[PYTHON\]\s*','',raw);raw=raw.split('[/PYTHON]')[0].strip();code,calltext=raw.rsplit('\nassert ',1)
 tree=ast.parse(code);functions=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
 if len(functions)!=1:raise ValueError('function count')
 function=functions[0]
 if function.decorator_list or function.args.defaults or function.args.kw_defaults or function.args.vararg or function.args.kwarg:raise ValueError('function signature')
 if any(not isinstance(n,(ast.FunctionDef,ast.ImportFrom))for n in tree.body):raise ValueError('top level')
 if any(isinstance(n,ast.ImportFrom)and n.module!='typing'for n in ast.walk(tree)):raise ValueError('import')
 if sum(isinstance(n,ast.FunctionDef)for n in ast.walk(tree))!=1:raise ValueError('nested function')
 if any(isinstance(n,FORBIDDEN)for n in ast.walk(tree)):raise ValueError('unsupported syntax')
 for n in ast.walk(function):
  if isinstance(n,ast.Name)and n.id.startswith('_'):raise ValueError('private name')
  if isinstance(n,ast.Attribute)and n.attr not in ALLOWED_METHODS:raise ValueError('attribute')
  if isinstance(n,ast.Call)and isinstance(n.func,ast.Name)and n.func.id not in ALLOWED_CALLS:raise ValueError('call')
  if isinstance(n,ast.Call)and not isinstance(n.func,(ast.Name,ast.Attribute)):raise ValueError('indirect call')
 lines=Counter(n.lineno for n in ast.walk(function)if isinstance(n,ast.stmt))
 if any(v>1 for v in lines.values()):raise ValueError('multiple statements same line')
 call=ast.parse(calltext.split('==')[0].strip(),mode='eval').body
 if not isinstance(call,ast.Call)or not isinstance(call.func,ast.Name)or call.func.id!=function.name or call.keywords:raise ValueError('input form')
 args=[literal(ast.unparse(a))for a in call.args]
 if len(args)!=len(function.args.posonlyargs+function.args.args):raise ValueError('argument count')
 answer=re.search(r'\[ANSWER\](.*?)\[/ANSWER\]',row['response'],re.S)
 if not answer:raise ValueError('answer absent')
 assertion=ast.parse(answer[1].strip()).body
 if len(assertion)!=1 or not isinstance(assertion[0],ast.Assert):raise ValueError('answer assertion')
 comparison=assertion[0].test
 if not isinstance(comparison,ast.Compare)or len(comparison.ops)!=1 or not isinstance(comparison.ops[0],ast.Eq):raise ValueError('answer comparison')
 if ast.dump(call)!=ast.dump(comparison.left):raise ValueError('answer input differs')
 expected=literal(ast.unparse(comparison.comparators[0]))
 local_names={n.id for n in ast.walk(function)if isinstance(n,ast.Name)and isinstance(n.ctx,ast.Store)}|{a.arg for a in function.args.args+function.args.posonlyargs}
 extracted=claims(row['response'],local_names)
 if not extracted:raise ValueError('no recognized literal state claims')
 return {'id':row['id'],'code':code,'function':function.name,'args':args,'args_literal':repr(tuple(args)),'expected':expected,'expected_literal':repr(expected),'claims':extracted,'response':row['response'],'code_sha256':digest(code),'raw_row_sha256':digest(json.dumps(row,sort_keys=True,separators=(',',':')))}
if __name__=='__main__':
 raw=(ROOT/'sources/pyx.jsonl').read_bytes();metadata=json.loads((ROOT/'sources/pyx-tree.json').read_text());entry=next(f for f in metadata if f['path']=='pyx.jsonl');assert len(raw)==entry['size'];assert hashlib.sha256(raw).hexdigest()==entry['lfs']['oid']
 rows=[json.loads(line)for line in raw.splitlines()];reasons=Counter();eligible=[]
 for row in rows:
  if not row['fwd_mnl']:continue
  try:eligible.append(parse(row))
  except (ValueError,SyntaxError,KeyError,IndexError,TypeError,AttributeError)as error:reasons[str(error)]+=1
 # Membership depends on input/code/format only, never execution or verdict.
 bycode={}
 for row in sorted(eligible,key=lambda r:digest('state-audit-input-v1|'+r['id'])):bycode.setdefault(row['code_sha256'],row)
 selected=sorted(bycode.values(),key=lambda r:digest('state-audit-function-v1|'+r['code_sha256']))[:128]
 report={'revision':'7f328668db983ff1d52deec102f65c4ca117e094','file_sha256':hashlib.sha256(raw).hexdigest(),'bytes':len(raw),'rows':len(rows),'forward_rows':sum(bool(r['fwd_mnl'])for r in rows),'eligible_rows':len(eligible),'eligible_code_clusters':len(bycode),'static_exclusions':dict(reasons),'selected_rows':len(selected),'selected_claims':sum(len(r['claims'])for r in selected),'source_programs_executed':0}
 (ROOT/'inputs/cohort.json').write_text(json.dumps(selected,indent=2,ensure_ascii=False)+'\n');(ROOT/'inputs/intake.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
