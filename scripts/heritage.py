"""Timber, stone and painted exteriors. Shingles use the roof's own tangent basis."""
from math import sin, cos, pi, hypot

PALETTES = {
    'timber_cottage': ((.85,.69,.46),(.122,.305,.335)),
    'stone_farmhouse': ((.53,.49,.405),(.22,.24,.27)),
    'merchant_house': ((.925,.695,.38),(.47,.116,.054)),
    'alpine_chalet': ((.64,.38,.175),(.105,.18,.23)),
    'rustic_workshop': ((.59,.49,.36),(.277,.166,.095)),
    'village_inn': ((.86,.625,.39),(.083,.285,.25)),
    'coastal_cottage': ((.84,.84,.74),(.065,.275,.47)),
    'forest_lodge': ((.53,.315,.166),(.115,.226,.11)),
}


def roof(m):
    w,d,h,r = m.w,m.d,m.h,m.rise
    b, beam = m.box, m.beam
    half = w/2 + (.66 if m.kind=='alpine_chalet' else .395)
    run = hypot(half,r)
    c,s = half/run,r/run
    high = h+r
    length = d+.72
    edge = high-w*r/(2*half)
    m.prism('gable','wall',[(-w/2,h),(w/2,h),(w/2,edge),(0,high),(-w/2,edge)],0,d)
    for side in (-1,1):
        normal = (side*s,0,c)
        axes = ((c,0,-side*s),(0,1,0),normal)
        def point(u,y,offset):
            return (side*(u*c+offset*s),y,high-u*s+offset*c)
        b('slope','iron' if m.lod==3 else 'tile1',point(run/2,0,0),
          (run,length,.14),axes=axes)
        if m.lod==3:
            rows,cols = round(run/.325),round(length/.38)
            dx,dy = run/rows,length/cols
            for row in range(rows):
                for col in range(cols):
                    center = point((row+.5)*dx,(col+.5)*dy-length/2,.101)
                    b('shingle','tile'+str(m.rng.randrange(5)),center,
                      (dx-.012,dy-.013,.078),axes=axes)
        if m.lod:
            for end in (-1,1):
                b('bargeboard','oak',point(run/2,end*(length/2+.028),.036),
                  (run+.07,.135,.21),axes=axes)
                if m.lod>=2:
                    y = end*(d/2+.078)
                    beam('knee brace','wood',(side*(w/2-.05),y,h-.67),
                         (side*(w/2-.72),y,h-.09),.106,4)
                    x = w*.241
                    b('gable post','wood',(side*x,y,h+(r-x*s/c)/2),(.115,.135,r-x*s/c),3)
            b('eave','wood',point(run-.055,0,-.073),(.139,length+.09,.16),3,axes)
            if m.lod==3:
                for i in range(9):
                    b('rafter tail','wood',point(run-.218,(i-4)*d/8,-.14),
                      (.42,.105,.123),axes=axes)
    if m.variant and m.lod>=2:
        # Shed dormers face away from the ridge. Their back edge enters the
        # main pitch, with the chimney always in the opposite roof quadrant.
        for side in ((1,-1) if m.variant==3 else (1,)):
            y = -.216*d
            front = half*.736
            rear = half*.284
            depth = front-rear
            width = min(1.6,d*(.315 if m.variant==2 else .238))
            sill = high-.736*r+.142
            height = .361*r
            x = side*(rear+front)*.5
            b('dormer','wall',(x,y,sill+height*.421),(depth,width,height*1.158),1)
            b('dormer roof','tile0',(x,y,sill+height+.062),
              (depth+.225,width+.201,.152),1)
            b('dormer pane','light',(side*(front+.026),y,sill+height*.556),
              (.068,width*.751,height*.663),1)
            b('dormer stile','wood',(side*(front+.067),y,sill+height*.56),
              (.071,.06,height*.722),1)
            for j in (-1,1):
                b('dormer jamb','wood',(side*(front+.029),y+j*width*.41,sill+height*.5),
                  (.116,.091,height),1)
    if m.lod==3:
        n = round(length/.4)
        for i in range(n):
            b('ridge cap','tile0',(0,((i+.5)/n-.5)*length,high+.099),(.265,length/n-.012,.221))
    else:
        b('ridge cap','tile0',(0,0,high+.083),(.242,length,.194))
    # The stack starts below the lowest point where the slope cuts its footprint.
    x,y = w*.234*(1 if m.variant%2==0 else -1),d*.203
    bottom = high-(abs(x)+.37)*s/c-.17
    top = high+.86
    b('stack','brick',(x,y,(bottom+top)/2),(.653,.651,top-bottom))
    b('coping','clay',(x,y,top+.077),(.824,.814,.166),1)
    if m.lod>=2:
        b('flue','grout',(x,y,top+.16),(.557,.538,.04),2)
        for i in range(1,int((top-bottom)/.214)):
            b('mortar','clay',(x,y,top-i*.214),(.668,.668,.026),10)
            if m.lod==3:
                for sign in (-1,1):
                    b('brick joint','clay',(x+(-1)**i*.1,y+sign*.328,top-i*.214+.107),
                      (.024,.018,.204))
                    b('brick joint','clay',(x+sign*.328,y+(-1)**i*.1,top-i*.214+.107),
                      (.018,.024,.204))
        radius = min(.45,r*.211)
        z = h+r*.367
        profile = [(radius*cos(i*pi/12),z+radius*sin(i*pi/12)) for i in range(24)]
        if m.lod==3:
            m.prism('round frame','wood',profile,-d/2-.06,.155)
            m.prism('oculus','light',[(a*.8,z+(b0-z)*.8) for a,b0 in profile],-d/2-.138,.04)
        else:
            m.prism('oculus','light',profile[::3],-d/2-.075,.15,1)
        for dx,dz in ((.049,1.85),(1.85,.049)):
            b('oculus lead','wood',(0,-d/2-.164,z),
              (max(.045,dx*radius),.059,max(.045,dz*radius)),2)


def window(m, face, u, z, flowers):
    def place(role,color,du,dz,offset,width,height,depth,p=0):
        if face in ('front','back'):
            sign = -1 if face=='front' else 1
            center,dims = (u+du,sign*(m.d/2+offset),z+dz),(width,depth,height)
        else:
            sign = 1 if face=='right' else -1
            center,dims = (sign*(m.w/2+offset),u+du,z+dz),(depth,width,height)
        m.box(role,color,center,dims,p)
    place('window','light',0,0,.065,1.05,1.105,.14)
    if not m.lod:
        return
    for sign in (-1,1):
        place('jamb','wood',sign*.564,0,.104,.102,1.29,.184,1)
        place('sill','oak',0,sign*.605,.148,1.351,.119,.305,1)
    place('mullion','wood',0,0,.155,.052,1.11,.069,2)
    place('transom','wood',0,0,.16,1.078,.052,.076,2)
    if flowers and m.lod>=2:
        place('flower box','oak',0,-.696,.271,1.19,.195,.30,5)
        place('box trim','honey',0,-.621,.284,1.246,.052,.315,5)
        place('planting','fern',0,-.534,.304,1.082,.164,.185,5)
        if m.lod==3:
            for j in range(8):
                a = u+(j-3.5)*.134
                x,y = (a,-m.d/2-.325) if face=='front' else (m.w/2+.325,a)
                m.tuft('foliage','pine' if j%2 else 'moss',x,y,z-.511,.135)
                m.tuft('petal','bloom' if j%3 else 'gold',x,y,z-.416,.082)


def annex(m):
    """Add function-specific massing even at long range."""
    b,w,d,h,k = m.box,m.w,m.d,m.h,m.kind
    if k=='stone_farmhouse':
        # A grain silo stands beside the farmhouse on its own stone footing.
        x,y = w/2+1.584,.134*d
        n = [6,8,14,24][m.lod]
        m.drum('silo','chalk',(x,y,h*.582),(.926,.926),h*1.164,n)
        m.drum('silo cap','tile1',(x,y,h*1.164+.405),(1.023,1.023),.841,n,0,.112)
        if m.lod:
            for j in range(4):
                m.drum('silo band','iron',(x,y,h*(.187+j*.291)),(.951,.951),.094,n,3)
            b('service hatch','oak',(x,y-.926,1.024),(.834,.138,1.761),2)
            if m.lod==3:
                for z in (.486,1.542):
                    b('hatch strap','iron',(x,y-1.011,z),(.856,.079,.095))
                for i in range(4):
                    b('hatch plank','honey',(x+(i-1.5)*.192,y-.996,1.026),
                      (.18,.035,1.66))
                b('hatch knob','gold',(x+.292,y-1.051,1.014),(.093,.086,.096))
                for i in range(16):
                    a = i*pi/8
                    b('silo seam','stone',(x+.913*cos(a),y+.913*sin(a),h*.582),
                      (.043,.043,h*1.164))
    if k=='village_inn':
        # A sheltered dining gallery extends along the street façade.
        y = -d/2
        b('gallery roof','tile1',(0,y-.833,2.842),(w+.377,1.918,.143),0,
          ((1,0,0),(0,.96,.28),(0,-.28,.96)))
        for sign in (-1,1):
            b('gallery post','wood',(sign*(w/2-.256),y-1.619,1.306),(.178,.174,2.612))
        if m.lod:
            b('gallery beam','oak',(0,y-1.621,2.516),(w+.189,.176,.177),1)
            for sign in (-1,1):
                x = sign*(w/2-.256)
                m.beam('gallery brace','wood',(x,y-1.621,1.858),
                       (x-sign*.69,y-1.621,2.523),.135,2)
            for x in (0,w*.377):
                b('lantern','iron',(x,y-1.646,2.276),(.274,.23,.431),3)
                b('lantern glass','light',(x,y-1.646,2.276),(.276,.254,.287),3)
            if m.lod==3:
                for i in range(16):
                    x = (i-7.5)*w/16
                    m.beam('gallery seam','tile0',(x,y-1.739,2.663),(x,y+.086,3.197),.066)
    if k=='rustic_workshop':
        # Stone kiln beside the lumber bench with a tapered brick chimney.
        x,y = w/2+1.193,d*.264
        b('kiln','stone',(x,y,1.014),(1.528,1.544,2.028))
        m.drum('kiln hood','iron',(x,y,2.47),(1.055,1.055),.929,8,0,.46)
        m.drum('kiln stack','brick',(x,y,3.81),(.431,.431),1.85,8,0,.782)
        if m.lod:
            b('kiln mouth','grout',(x+.753,y,.981),(.116,1.133,1.11),1)
            b('embers','light',(x+.815,y,.619),(.083,.974,.267),2)
            for i in range(4):
                m.drum('kiln band','iron',(x,y,3.191+i*.486),(.449-i*.019,)*2,.096,8,3)
    if k=='forest_lodge':
        # Covered entry with a smaller cross section than the main gable.
        x,y = -w*.203,-d/2-.749
        m.prism('portico','oak',[(x-.982,2.539),(x+.982,2.539),(x,3.188)],y,1.683)
        for sign in (-1,1):
            b('log post','wood',(x+sign*.816,y-.624,1.283),(.166,.162,2.566))
            b('portico roof','tile1',(x+sign*.53,y,2.913),(1.327,1.825,.126),0,
              ((.83205,0,-sign*.55470),(0,1,0),(sign*.55470,0,.83205)))
        if m.lod:
            b('portico tie','wood',(x,y-.826,2.541),(2.178,.153,.152),1)
            for j in range(9):
                b('log course','oak',(0,d/2,.811+j*.287),(w,.1,.047),8)


def special(m):
    b,w,d,h,k = m.box,m.w,m.d,m.h,m.kind
    if k=='merchant_house':
        for i in range(7):
            x = .205*w+(i-3)*.26
            b('canvas','brick' if i%2 else 'chalk',
              (x,-d/2-.514,2.61),(.259,1.059,.086),1,
              ((1,0,0),(0,.96,.28),(0,-.28,.96)))
            b('valance','brick' if i%2 else 'chalk',(x,-d/2-1,2.407),(.258,.072,.153),3)
        x = -w*.434
        b('bracket','iron',(x,-d/2-.544,3.11),(.1,1.131,.11))
        b('sign','oak',(x,-d/2-.71,2.78),(.15,.677,.596))
        for sign in (-1,1):
            b('sign inlay','gold',(x+sign*.079,-d/2-.71,2.78),(.022,.42,.239),5)
    elif k in ('alpine_chalet','forest_lodge'):
        # A ground-level covered veranda keeps the windows clear.
        x = w/2+.794
        b('veranda','oak',(x,0,.16),(1.644,d,.32))
        b('porch roof','tile1',(x,0,h-.59),(1.81,d+.33,.168),0,
          ((.96,0,-.28),(0,1,0),(.28,0,.96)))
        for j in (-1,0,1):
            b('porch post','wood',(x+.693,j*(d/2-.11),(h-.78)/2),(.171,.172,h-.78))
        b('porch rail','oak',(x+.69,0,1.08),(.125,d,.117),1)
        for i in range(15):
            b('baluster','wood',(x+.685,(i-7)*(d-.36)/14,.686),(.071,.067,.755),7)
    elif k=='rustic_workshop':
        b('workbench','oak',(w/2+.515,-.762,.984),(.929,1.98,.16))
        for y in (-1.564,.04):
            b('trestle','wood',(w/2+.515,y,.46),(.786,.17,.92))
        for i in range(4):
            b('lumber','honey',(w/2+.31+i*.17,-.762,1.142),(.16,2.04,.16),4)
    elif k=='stone_farmhouse':
        for sign in (-1,1):
            for i in range(8):
                b('quoin','chalk' if i%2 else 'stone',
                  (sign*(w/2-.104),-d/2,.71+i*.315),(.49 if i%2 else .38,.389,.302),4)
    elif k=='coastal_cottage':
        for i in range(10):
            for sign in (-1,1):
                b('painted siding','snow',(sign*w/2,0,.75+i*.244),(.042,d,.041),8)
        for sign in (-1,1):
            b('shutter','blue',(w*.21+sign*.744,-d/2-.083,1.803),(.237,.143,1.175),3)


def build(m):
    w,d,h,k = m.w,m.d,m.h,m.kind
    b = m.box
    wall,tile = PALETTES[k]
    m.colors['wall'] = wall
    for i in range(5):
        m.colors['tile'+str(i)] = tuple(c*(.77+.125*i) for c in tile)
    rx,ry = w*.73+.96,d*.73+.98
    if k in ('stone_farmhouse','rustic_workshop'):
        rx += 1.067 if k=='stone_farmhouse' else .699
    if k in ('village_inn','forest_lodge'):
        ry += .804
    n = [8,16,24,48][m.lod]
    m.drum('garden','grass',(0,0,.096),(rx,ry),.192,n)
    if m.lod:
        m.drum('earth','stone',(0,0,.069),(rx+.01,ry+.01),.138,n,1)
    b('foundation','stone',(0,0,.399),(w+.15,d+.15,.442))
    b('walls','wall',(0,0,(h+.606)/2),(w,d,h-.606))
    roof(m)
    annex(m)
    x = -w*.203
    y = -d/2
    b('entrance','oak',(x,y-.119,1.448),(1.075,.257,2.066))
    b('step','chalk',(x,y-.438,.311),(1.57,.899,.258))
    window(m,'front',w*.21,1.803,True)
    if not m.lod:
        return
    for sign in (-1,1):
        for side in (-1,1):
            b('corner','wood',(sign*w/2,side*d/2,(h+.584)/2),(.173,.177,h-.584))
        b('jamb','wood',(x+sign*.584,y-.148,1.476),(.115,.319,2.189))
        for z in (.683,h-.064):
            b('tie','wood',(0,sign*(d/2+.046),z),(w+.15,.158,.153),1)
            b('tie','wood',(sign*(w/2+.046),0,z),(.158,d+.153,.153),1)
        b('strap','wood',(x,y-.309,1.451+sign*.711),(1.062,.076,.094),2)
        if sign<0 or k not in ('stone_farmhouse','rustic_workshop'):
            window(m,'right',sign*d*.243,1.803,True)
    b('lintel','wood',(x,y-.167,2.535),(1.346,.293,.161))
    b('knob','gold',(x+.358,y-.313,1.363),(.131,.146,.132),2)
    b('tread','stone',(x,y-1.013,.25),(1.716,.415,.137),2)
    special(m)
    if m.lod>=2:
        for i in range(6):
            b('door board','honey' if i%3==0 else 'oak',
              (x+(i-2.5)*.17,y-.25,1.441),(.158,.074,2.013),3)
        for side in ('right','left'):
            b('side post','wood',((1 if side=='right' else -1)*w/2,0,(h+.59)/2),
              (.15,.142,h-.59),3)
        for j in (-1,1):
            window(m,'left',j*d*.243,1.803,False)
            window(m,'back',j*w*.23,1.803,False)
            if k in ('merchant_house','village_inn'):
                window(m,'front',j*w*.221,h-.979,False)
        for i in range(16):
            a = i*pi/8+.12
            px,py = (rx-.62)*cos(a),(ry-.62)*sin(a)
            if (py<y and k in ('village_inn','forest_lodge')) or (px>w/2 and k=='stone_farmhouse'):
                continue
            if (py < y and abs(px-x)<1.16) or (px>w/2 and k in (
                    'alpine_chalet','forest_lodge','rustic_workshop')):
                continue
            m.tuft('garden shrub',['fern','moss','pine','stone'][i%4],px,py,.19,
                   m.rng.uniform(.22,.51),6)
            if m.lod==3:
                m.tuft('garden herb','pine',px-.21,py+.17,.19,.213)
                m.tuft('pebble','stone',px+.19,py-.164,.19,.145)
        if m.lod==3:
            for sign in (-1,1):
                for i in range(7):
                    b('ashlar','stone' if i%3 else 'chalk',
                      (sign*(w/2+.042),(i-3)*d/7,.398),(.141,d/7-.023,.427))
                    b('ashlar','stone' if i%3 else 'chalk',
                      ((i-3)*w/7,sign*(d/2+.042),.398),(w/7-.023,.143,.425))
            for i in range(3):
                m.drum('path','stone',(x+(-1)**i*.077,y-1.38-i*.21,.21),(.249,.116),.062,6)
