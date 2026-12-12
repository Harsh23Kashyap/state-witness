"""Trace matching is a claim-level observation, never a whole-explanation certificate."""
import ast

def verdict(row,run):
 if run['status']!='completed':return {'final_only':'unresolved','trace_gate':'unresolved','claims':[]}
 observations={};opaque=set()
 for event in run['events']:
  for name,representation in event['changed'].items():
   try:value=ast.literal_eval(representation)
   except (ValueError,SyntaxError):opaque.add(name);continue
   observations.setdefault(name,[]).append(value)
 checked=[]
 for claim in row['claims']:
  expected=ast.literal_eval(claim['literal']);values=observations.get(claim['name'],[])
  state='trace_match'if any(type(value)is type(expected)and value==expected for value in values)else'unsupported'if claim['name']in opaque or not values else'no_trace_match'
  checked.append({**claim,'state':state})
 final='accepted'if run['final_equal']else'rejected'
 gate='rejected'if final=='rejected'or any(c['state']=='no_trace_match'for c in checked)else'unresolved'if any(c['state']=='unsupported'for c in checked)else'no_mismatch_observed'
 return {'final_only':final,'trace_gate':gate,'claims':checked}
