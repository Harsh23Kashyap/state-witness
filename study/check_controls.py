import json,subprocess,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from verdict import verdict
from intake import claims
root=Path(__file__).resolve().parents[1]
fixtures=[
 ('overwritten','def f(x):\n    y=x+1\n    y=0\n    return y',(2,),0,[('y',3,'trace_match'),('y',8,'no_trace_match')]),
 ('alias','def f(x):\n    y=x\n    y.append(4)\n    return len(x)',([1,2],),3,[('x',[1,2,4],'trace_match'),('y',[1,2],'trace_match')]),
 ('loop','def f(x):\n    total=0\n    for a in x:\n        total+=a\n    return total',([1,2,3],),6,[('total',3,'trace_match'),('total',4,'no_trace_match')]),
 ('tuple','def f(x):\n    y=x\n    return y',((1,2),),(1,2),[('y',(1,2),'trace_match'),('y',[1,2],'no_trace_match')]),
 ('dictionary','def f(x):\n    y=x[1]\n    return y',({1:'a'},),'a',[('x',{1:'a'},'trace_match')]),
 ('opaque','def f(x):\n    y=reversed(x)\n    return list(y)',([1,2],),[2,1],[('y',[],'unsupported')]),
]
report=[]
for name,code,args,expected,spec in fixtures:
 row={'id':name,'code':code,'function':'f','args_literal':repr(args),'expected_literal':repr(expected),'claims':[{'name':n,'literal':repr(v)}for n,v,state in spec]}
 p=subprocess.run([sys.executable,str(root/'study/worker.py')],input=json.dumps(row),text=True,capture_output=True,timeout=5,check=True);run=json.loads(p.stdout);assert run['status']=='completed',(name,run);assert run['final_equal'],name
 checked=verdict(row,run);assert[c['state']for c in checked['claims']]==[state for n,v,state in spec],(name,checked)
 report.append({'fixture':name,'states':[c['state']for c in checked['claims']],'passed':True})
text='### Execution Simulation\n`x = (1, 2)`\n`y` becomes `[3]`\n[/MONOLOGUE]';extracted=claims(text,{'x','y'});assert len(extracted)==2
for claim in extracted:assert text[claim['start']:claim['end']]==claim['text']
(root/'inputs/control-check.json').write_text(json.dumps({'fixtures':report,'span_roundtrip':True,'source_programs_executed':0},indent=2)+'\n');print('6 independently specified trace fixtures and extraction offsets passed')
