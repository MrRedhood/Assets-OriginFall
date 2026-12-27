"""Coarse architectural similarity screening, independent of decorative seed."""
import math
def signature(plan):
 w,d,h=(float(plan[k]) for k in ('width','depth','height'))
 if min(w,d,h)<=0:raise ValueError('Invalid dimensions')
 return {'era':plan.get('era'),'function':plan.get('function'),'roof':plan.get('roof_type'),'construction':plan.get('construction'),'ratios':[math.log(w/d),math.log(h/w),float(plan.get('rise',0))/h]}
def similarity(a,b):
 if a['era']!=b['era']:return 0.0
 categorical=sum(a[k]==b[k] for k in ('function','roof','construction'))/3
 distance=math.sqrt(sum((x-y)**2 for x,y in zip(a['ratios'],b['ratios'])))
 return .5*categorical+.5*math.exp(-distance*3)
