"""One bounded, statically gated function. No imports or general builtins exposed."""
import ast
import builtins
import json
import resource
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from intake import ALLOWED_CALLS
class BudgetExceeded(Exception):pass
def run(row):
 tree=ast.parse(row['code']);tree.body=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
 fn=tree.body[0];fn.returns=None
 for arg in fn.args.posonlyargs+fn.args.args+fn.args.kwonlyargs:arg.annotation=None
 code=compile(ast.fix_missing_locations(tree),'<released-function>','exec')
 namespace={'__builtins__':{name:getattr(builtins,name)for name in ALLOWED_CALLS}}
 exec(code,namespace);function=namespace[row['function']];events=[];previous={};ops=0;started=time.monotonic()
 def capture(frame,event,arg):
  nonlocal ops,previous
  if frame.f_code is not function.__code__:return None
  frame.f_trace_opcodes=True;ops+=1
  if ops>50000 or len(events)>5000 or time.monotonic()-started>2:raise BudgetExceeded('trace resource cap')
  changed={}
  for name,value in frame.f_locals.items():
   representation=repr(value)
   if len(representation)>20000:raise BudgetExceeded('state representation cap')
   if previous.get(name)!=representation:changed[name]=representation
  removed=sorted(set(previous)-set(frame.f_locals))
  if changed or removed or event in ['call','return']:
   events.append({'event':event,'line':frame.f_lineno,'offset':frame.f_lasti,'changed':changed,'removed':removed})
  previous={name:repr(value)for name,value in frame.f_locals.items()}
  return capture
 try:
  sys.settrace(capture);actual=function(*ast.literal_eval(row['args_literal']));sys.settrace(None)
  representation=repr(actual)
  if len(representation)>20000:raise BudgetExceeded('output cap')
  parsed=ast.literal_eval(representation)
  return {'status':'completed','output_literal':representation,'final_equal':parsed==ast.literal_eval(row['expected_literal']),'events':events,'trace_events':ops,'elapsed_seconds':time.monotonic()-started}
 except Exception as error:
  sys.settrace(None)
  return {'status':'resource_limited'if isinstance(error,BudgetExceeded)else'execution_error','error_type':type(error).__name__,'error':str(error)[:300],'events':events,'trace_events':ops,'elapsed_seconds':time.monotonic()-started}
if __name__=='__main__':
 resource.setrlimit(resource.RLIMIT_CPU,(3,3))
 resource.setrlimit(resource.RLIMIT_FSIZE,(8*1024*1024,8*1024*1024))
 print(json.dumps(run(json.load(sys.stdin)),allow_nan=False))
