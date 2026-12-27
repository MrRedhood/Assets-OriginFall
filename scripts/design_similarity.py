"""Compare form independently of scale, decorations and procedural tint."""
import math


def signature(plan):
    w,d,h = (float(plan[k]) for k in ('width','depth','height'))
    if min(w,d,h)<=0:
        raise ValueError('Invalid dimensions')
    return dict(era=plan['era'],function=plan['function'],roof=plan['roof_type'],
                construction=plan['construction'],variant=plan['variant'],
                ratios=(math.log(w/d),math.log(h/w),plan['rise']/h))


def similarity(a,b):
    if a['era']!=b['era']:
        return 0.
    categorical = sum(a[k]==b[k] for k in ('function','roof','construction','variant'))/4
    distance = math.dist(a['ratios'],b['ratios'])
    return .5*categorical+.5*math.exp(-distance*3)
