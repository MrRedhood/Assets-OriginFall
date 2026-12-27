"""Catalog draft geometry. Dimensions are local metres, with shared semantic parts."""
from math import pi,sin,cos
from geometry import Model

NETWORK = {'roundabout','kiosk','road','rail','bridge','parking','yard','pad','dock','stop','crossing','stairs','barrier','portal'}
PLANT = {'tower','tank','well','solar','wind','loom','pond','turbine'}
FACILITY = {'garden','arena','hall','campus','shed','courtyard','fort','market','shelter','terminal'}
VEHICLE = {'aircraft','train','ship','truck','cycle','cart','rocket','rotor'}
ORGANIC = {'figure','garment','quadruped','bird','insect','serpent','fish'}
KINDS = NETWORK|PLANT|FACILITY|VEHICLE|ORGANIC


def network(m,n):
    b,k=m.box,m.kind
    length=9+2*n
    width=4+2*n
    if k=='kiosk':
        b('housing','steel',(0,0,1),(.98,.76,2))
        b('display','ocean',(0,-.382,1.44),(.788,.085,.577))
        b('cap','jade',(0,0,2.053),(1.188,1.106,.151))
        for j in range(4):
            b('line','led',(0,-.43,1.299+j*.095),(.557,.022,.036),1)
            for i in range(3):
                b('key','silver',((i-1)*.153,-.401,.981-j*.088),(.107,.054,.059),2)
        return
    if k=='roundabout':
        m.drum('traffic circle','asphalt',(0,0,.118),(7,7),.236,12+m.lod*10)
        m.drum('island','grass',(0,0,.321),(3,3),.196,10+m.lod*6)
        for i in range(8+6*m.lod):
            a=2*pi*i/(8+6*m.lod)
            b('paint','snow',(5*cos(a),5*sin(a),.237),(.146,.148,.021),1)
        return
    if k=='stairs':
        for i in range(11):
            b('step','stone',(0,(i-5)*.34,.085*(i+1)),(3,.34,.17*(i+1)))
        for s in (-1,1):
            m.beam('handrail','steel',(s*1.4,-1.7,1),(s*1.4,1.7,2.7),.08)
            for i in range(11):
                b('rail post','steel',(s*1.4,(i-5)*.34,.17*i+.58),(.056,.056,.86),1)
                b('nosing','gold',(0,(i-5)*.34-.135,.17*(i+1)),(2.7,.056,.016),2)
        return
    elevated=k in ('dock','bridge')
    z=1.6 if elevated else .2
    if k=='pad':
        m.drum('apron','asphalt',(0,0,.1),(6,6),.2,8+6*m.lod)
        for x in (-1.4,1.4):
            b('marker','snow',(x,0,.21),(.46,4,.024))
        b('marker','snow',(0,0,.21),(2.36,.46,.024))
        for i in range(8):
            m.drum('beacon','led',(5.4*cos(i*pi/4),5.4*sin(i*pi/4),.26),(.118,.118),.144,6,1)
        return
    b('deck','oak' if k=='dock' else 'asphalt',(0,0,z-.1),(width,length,.2))
    for s in (-1,1):
        x=s*(width/2-.23)
        if elevated:
            for y in (-length*.39,length*.39):
                m.drum('pile','wood' if k=='dock' else 'stone',(x,y,.84),(.24,.24),1.68,6)
                m.drum('collar','iron',(x,y,1.39),(.31,.31),.22,8,1)
            b('stringer','steel',(x,0,1.411),(.36,length,.23))
        if k in ('bridge','barrier','dock'):
            b('rail','iron',(x,0,z+.911),(.115,length,.128))
            for j in range(3+4*m.lod):
                y=(j/(2+4*m.lod)-.5)*(length-.24)
                b('post','wood' if k=='dock' else 'steel',(x,y,z+.45),(.127,.127,.91),int(j%2==1))
        elif k=='rail':
            b('rail','steel',(s*.745,0,z+.176),(.144,length,.191))
        elif k=='portal':
            b('abutment','stone',(x,0,2.3),(.64,2,4.32))
        else:
            b('kerb','silver',(x,0,z+.07),(.31,length,.155))
        if k=='stop':
            b('column','steel',(s*2,1,1.64),(.166,.166,2.88))
            b('leg','steel',(s*1.31,.68,.454),(.124,.344,.511))
    if k=='portal':
        b('lintel','stone',(0,0,4.7),(width+.44,2.3,.711))
    if k=='stop':
        b('shelter','jade',(0,.47,3.12),(4.79,2.47,.192))
        b('screen','ocean',(0,1.08,1.62),(4,.11,2.67))
        b('seat','oak',(0,.63,.741),(3.11,.596,.153))
        b('route board','navy',(0,-.76,2.97),(2.37,.121,.46))
        b('bench back','oak',(0,.91,1.038),(3.11,.085,.531),2)
        for i in range(6):
            b('display','led',((i-2.5)*.33,-.832,2.97),(.24,.025,.156),1)
    if k=='yard':
        for i in range(n):
            x=(i-(n-1)*.5)*2.69
            b('container',['jade','clay','blue'][i],(x,1,1.47),(2.47,6,2.54))
            b('locking bar','silver',(x,-2.074,1.47),(.115,.094,2.44),2)
            for j in range(8):
                b('rib','steel',(x+(j-3.5)*.31,-2,1.48),(.044,.09,2.36),1)
    count=5+m.lod*5
    for i in range(count):
        y=((i+.5)/count-.5)*length
        if k=='rail':
            b('sleeper','wood',(0,y,z+.06),(2.56,.244,.123))
        elif k=='dock':
            b('plank','honey',(0,y,z+.014),(width-.77,length/count-.036,.034),1)
        elif k=='crossing':
            b('zebra','snow',(0,y,z+.012),(width-.97,.27,.029))
        elif k=='parking':
            for s in (-1,1):
                b('bay','snow',(s*width*.31,y,z+.012),(width*.245,.061,.026),1)
        elif k in ('bridge','portal','road','barrier'):
            b('lane','gold',(0,y,z+.009),(.133,length/count*.54,.021),1)


def facility(m,n):
    b,k=m.box,m.kind
    w,d=6+2*n,5+n
    historic=k in ('fort','market','courtyard','shelter')
    wall='sand' if historic else 'silver'
    wall={'adobe':'sand','stone':'stone','timber':'oak','bamboo':'honey',
          'steel':'silver','concrete':'chalk'}.get(m.design.get('material_hint'),wall)
    trim='oak' if historic else 'steel'
    b('plinth','stone',(0,0,.12),(w+.52,d+.65,.24))
    if k in ('arena','garden'):
        b('field','grass',(0,0,.252),(w,d,.071))
        for s in (-1,1):
            for i in range(3):
                if k=='arena':
                    b('stand','steel',(s*(w/2-1.55+i*.59),0,.512+i*.209),(.613,d,.487+i*.418))
                    for j in range(3+3*m.lod):
                        b('seat','jade',(s*(w/2-1.55+i*.59),(j/(2+3*m.lod)-.5)*(d-.54),.81+i*.418),
                          (.43,.39,.127),1)
                else:
                    x=s*(w/2-.58-i*.99)
                    b('bed','wood',(x,0,.354),(.86,d-.45,.164))
                    for j in range(2+2*m.lod):
                        m.tuft('crop','fern',x,(j/(1+2*m.lod)-.5)*(d-1),.441,.413,1)
    elif k in ('market','shelter','terminal'):
        for s in (-1,1):
            for t in (-1,1):
                b('column',trim,(s*(w/2-.4),t*(d/2-.4),1.65),(.226,.236,2.92))
        m.prism('canopy','brick' if historic else 'jade',
                [(-w/2-.27,3),(w/2+.27,3),(0,4.26)],0,d+.53)
        b('back wall',wall,(0,d/2-.38,1.58),(w-.7,.22,2.81))
        for j in range(n):
            x=(j-(n-1)/2)*w/n
            b('counter' if historic else 'gate',trim,(x,0,.72),(w/n*.78,.74,.96))
            b('countertop','honey' if historic else 'pearl',(x,0,1.23),(w/n*.8,.86,.127),1)
            for i in range(4):
                b('sign','gold' if historic else 'led',(x+(i-1.5)*.49,d/2-.512,2),(.36,.071,.52),2)
    elif k in ('fort','courtyard','campus'):
        for s in (-1,1):
            b('wing',wall,(s*(w/2-1),0,1.84),(2,d,3.26))
            b('parapet',trim,(s*(w/2-1),0,3.51),(2.18,d+.15,.21))
            if k=='fort':
                for t in (-1,1):
                    b('turret','stone',(s*(w/2-1),t*(d/2-.8),2.32),(2.43,2.44,4.64))
                    for i in range(4):
                        b('merlon','stone',(s*(w/2-1)+(-1)**i*.96,t*(d/2-.8)+(i//2-.5)*1.9,4.89),(.48,.48,.50),1)
            for i in range(3+n):
                b('side pane','blue',(s*w/2,(i-(2+n)*.5)*.897,1.93),(.105,.56,1.32),1)
        b('rear range',wall,(0,d/2-1,1.83),(w-3.96,2,3.23))
        b('portal',trim,(0,d/2-2,1.37),(1.87,.15,2.3))
        if k=='campus':
            b('upper storey','pearl',(0,d/2-1,4.63),(w,2.13,2.44))
            b('library glazing','blue',(0,d/2-2.08,4.68),(w-.54,.102,1.38))
    else:
        h=3.9 if k=='shed' else 3.18
        b('shell',wall,(0,0,h/2+.2),(w,d,h))
        m.prism('roof',trim,[(-w/2-.24,h+.18),(w/2+.24,h+.18),(0,h+1.684)],0,d+.35)
        if k=='hall':
            for s in (-1,1):
                b('portico','chalk',(s*w*.27,-d/2-.91,1.57),(.37,.37,2.73))
            b('pediment','pearl',(0,-d/2-.56,2.966),(w*.73,1.48,.286))
        for j in range(n):
            x=(j-(n-1)/2)*w/n
            b('entrance','navy',(x,-d/2,1.451),(2.13,.153,2.46))
            for i in range(7):
                b('shutter','silver' if k=='shed' else 'blue',(x,-d/2-.09,.48+i*.319),(2,.066,.274),1)
        for s in (-1,1):
            for j in range(5):
                b('clerestory','ocean',(s*w/2,(j-2)*1.058,h-.572),(.139,.932,.831),1)
    for i in range(2*n+2):
        b('paver','chalk',((i-(2*n+1)*.5)*.56,-d/2-.151,.246),(.536,.282,.027),2)


def equipment(m,n):
    b,k=m.box,m.kind
    if k in ('tower','tank','well','pond','wind','turbine'):
        radius={'well':1.25,'pond':3.6,'tank':2.2}.get(k,1.18)
        h={'well':.83,'pond':.37,'tank':4.38}.get(k,5+n)
        segments=8+4*m.lod
        m.drum('body','stone' if k=='well' else 'silver',(0,0,h/2),(radius,radius),h,segments,
               taper=.46 if h>5 else 1)
        for z in (.1,h-.116):
            r=radius*(.5 if z>5 else 1)+.061
            m.drum('rim','steel',(0,0,z),(r,r),.164,segments,1)
        if k in ('well','pond'):
            m.drum('water','ocean',(0,0,h),(.85*radius,)*2,.047,segments)
            if k=='well':
                for s in (-1,1):
                    b('upright','wood',(s,0,1.72),(.16,.16,1.82))
                m.prism('cap','brick',[(-1.54,2.57),(1.54,2.57),(0,3.42)],0,1.88)
                m.beam('shaft','oak',(-1.28,0,1.81),(1.28,0,1.81),.156)
        elif k in ('wind','turbine'):
            b('hub','jade',(0,-.51,h),(.77,1.26,.793))
            for i in range(3):
                a=i*2*pi/3+.25
                m.beam('blade','pearl',(0,-1.14,h),(3.67*cos(a),-1.14,h+3.67*sin(a)),.32)
        elif k=='tower':
            m.drum('lookout','blue',(0,0,h+.63),(1.62,1.62),1.28,segments)
            m.drum('cap','pearl',(0,0,h+1.31),(1.87,1.87),.19,segments)
            b('antenna','iron',(0,0,h+2),(.16,.16,1.42))
        else:
            m.drum('cap','steel',(0,0,h+.24),(radius+.08,)*2,.52,segments,taper=.31)
        for j in range(6+4*m.lod):
            a=j*2*pi/(6+4*m.lod)
            end=radius*(.46 if h>5 else 1)
            m.beam('rib','steel',(radius*cos(a),radius*sin(a),.05),(end*cos(a),end*sin(a),h),.062,2)
    elif k=='solar':
        for j in range(n):
            x=3*(j-(n-1)/2)
            b('support','steel',(x,0,.663),(.185,.185,1.326))
            axes=((1,0,0),(0,.96,.28),(0,-.28,.96))
            b('panel','cobalt',(x,0,1.36),(2.91,3.8,.165),0,axes)
            for i in range(8):
                b('busbar','silver',(x+(i-3.5)*.372,-.026,1.445),(.035,3.74,.022),1,axes)
            for i in range(10):
                b('grid','silver',(x,(i-4.5)*.368-.026,1.452+(i-4.5)*.1073),(2.87,.029,.022),2,axes)
    else:
        for s in (-1,1):
            b('frame','wood',(s*.89,0,1.06),(.124,.178,2.12))
            b('foot','oak',(s*.89,0,.071),(.188,1.08,.142))
        for z in (.42,1.96):
            b('beam','oak',(0,0,z),(2.12,.156,.124))
        b('fabric','clay',(0,0,.83),(1.55,.038,.864))
        for j in range(8+8*m.lod):
            b('warp','chalk',((j/(7+8*m.lod)-.5)*1.54,0,1.594),(.018,.021,.722),1)


def vehicle(m,n):
    b,k=m.box,m.kind
    if k=='rocket':
        m.drum('fuselage','pearl',(0,0,3),(.68,.68),6,8+6*m.lod)
        m.drum('nose','clay',(0,0,6.84),(.68,.68),1.7,8+6*m.lod,0,.072)
        for i in range(4):
            m.drum('band','iron',(0,0,1+i*1.271),(.696,.696),.138,8+6*m.lod,1)
        return
    if k=='ship':
        m.loft('hull','navy',[(x*.7,y,0) for x,y in [(-1,-3),(1,-3),(1,2),(0,3),(-1,2)]],
               [(x,y,1.22) for x,y in [(-1.55,-3.5),(1.55,-3.5),(1.55,2),(0,4),(-1.55,2)]])
        b('cabin','pearl',(0,-.9,1.827),(2.11,2.66,1.237))
        b('wheelhouse','ocean',(0,-.9,2.534),(2.04,2.56,.39))
        b('roof','pearl',(0,-.9,2.77),(2.27,2.787,.143))
        b('mast','steel',(0,-1,3.48),(.11,.11,1.55))
        for s in (-1,1):
            b('stripe','gold',(s*1.041,-.9,1.823),(.051,2.58,.117),2)
            b('rail','silver',(s*1.424,-.73,1.723),(.061,5.16,.067),1)
            for i in range(8):
                b('post','silver',(s*1.424,-3.2+i*.712,1.475),(.043,.046,.506),1)
        return
    air=k in ('rotor','aircraft')
    thin=k=='cycle'
    w=.29 if thin else 1.78
    l=2.18 if thin else 6.3 if air or k=='train' else 4.31
    for sign in (-1,1):
        for side in ((0,) if thin else (-1,1)):
            x,y=side*w*.486,sign*l*.321
            for hub in range(1+int(m.lod>0)):
                m.drum('hub' if hub else 'wheel','silver' if hub else 'iron',
                       (0,0,0),(.202,.202) if hub else (.39,.39),.321 if hub else .27,6+4*m.lod)
                p=m.parts[-1]
                p.vertices=[(x+c,y+a,.39+b0) for a,b0,c in p.vertices]
    b('chassis','steel',(0,0,.79),(w,l,.315))
    if air:
        b('fuselage','pearl',(0,0,1.24),(w*.723,l,.909))
        b('cockpit','ocean',(0,-l*.321,1.752),(1.188,1.271,.591))
        b('tail','jade',(0,l*.409,2.006),(.192,.986,1.493))
        if k=='rotor':
            b('mast','steel',(0,0,2.328),(.147,.144,1.41))
            for dx,dy in ((.184,7),(7,.184)):
                b('rotor','iron',(0,0,3.04),(dx,dy,.09))
        else:
            b('wing','silver',(0,0,1.171),(9.131,1.471,.166))
            b('stabilizer','silver',(0,l*.414,1.579),(3.879,.811,.149))
    elif thin:
        b('seat','oak',(0,.31,1.07),(.412,.62,.259))
        b('stem','steel',(0,-.67,1.21),(.12,.12,.889))
        b('handlebars','iron',(0,-.67,1.62),(.971,.148,.125))
    elif k=='cart':
        for s in (-1,1):
            b('side','oak',(s*.829,0,1.241),(.137,l,.641))
            b('shaft','wood',(s*.582,-l*.65,.815),(.119,l*.65,.121))
    else:
        b('cab','jade',(0,-l*.32,1.331),(w,1.416,.891))
        b('windshield','blue',(0,-l*.32,1.969),(w*.95,1.371,.61))
        b('roof','silver',(0,-l*.32,2.3),(w,1.472,.117))
        b('cargo','pearl',(0,.192*l,1.69),(w*.97,l*.589,1.622))
        for s in (-1,1):
            b('headlamp','light',(s*.619,-l*.32-.719,1.21),(.309,.079,.19),1)
            for j in range(7):
                if k=='train':
                    continue
                b('vent','steel',(s*w*.49,l*(.001+.069*j),1.726),(.074,.069,1.329),2)
    for s in (-1,1):
        b('trim','gold',(s*w*.49,0,.831),(.057,l*.879,.068),2)


def organic(m,n):
    # Static volume studies only. These need species-specific sculpting and rigging.
    k=m.kind
    def form(role,color,center,radii):
        x,y,z=center
        rx,ry,rz=radii
        segments=[4,6,10,16][m.lod]
        rings=[2,3,5,8][m.lod]
        vertices=[(x,y,z-rz)]
        faces=[]
        for j in range(1,rings):
            t=pi*j/rings
            for i in range(segments):
                a=2*pi*i/segments
                vertices.append((x+rx*cos(a)*sin(t),y+ry*sin(a)*sin(t),z-rz*cos(t)))
                u=1+(j-1)*segments+i
                v=1+(j-1)*segments+(i+1)%segments
                if j==1:
                    faces.append((0,v,u))
                else:
                    faces.append((u-segments,v-segments,v,u))
                if j==rings-1:
                    faces.append((u,v,1+(rings-1)*segments))
        vertices.append((x,y,z+rz))
        m.add(role,color,vertices,faces)
    if k in ('figure','garment'):
        m.drum('coat','jade',(0,0,1.066),(.299,.211),.692,6+4*m.lod,0,.826)
        m.drum('belt','oak',(0,0,.994),(.294,.207),.093,6+4*m.lod)
        for s in (-1,1):
            m.beam('sleeve','jade',(s*.193,0,1.352),(s*.42,0,.837),.143)
            if k=='figure':
                m.beam('leg','navy',(s*.118,0,.811),(s*.139,0,.069),.159)
                form('boot','wood',(s*.139,-.041,.085),(.109,.187,.085))
        if k=='figure':
            form('head','sand',(0,0,1.546),(.15,.169,.196))
            form('hair','wood',(0,.031,1.663),(.162,.172,.097))
    elif k=='serpent':
        for j in range(9):
            form('segment','pine',(.34*sin(j*.79),j*.244,.144),(.176,.237,.144))
    else:
        height=.91 if k=='quadruped' else .558
        form('torso','oak' if k=='quadruped' else 'jade',(0,0,height),(.361,.761,.393))
        form('head','sand',(0,-.672,height+.19),(.26,.311,.276))
        for s in (-1,1):
            form('eye','iron',(s*.139,-.919,height+.248),(.048,.048,.048))
            if k=='quadruped':
                for side in (-1,1):
                    m.beam('leg','wood',(s*.212,side*.423,.85),(s*.212,side*.423,.071),.159)
                    form('foot','iron',(s*.212,side*.423,.086),(.109,.139,.086))
                form('ear','wood',(s*.165,-.629,1.31),(.081,.082,.157))
            else:
                form('fin' if k=='fish' else 'wing','blue',(s*.453,.061,.592),
                     (.32 if k=='fish' else .687,.354,.085))
                if k=='bird':
                    m.beam('leg','gold',(s*.113,0,.319),(s*.113,0,.043),.056)
                if k=='insect':
                    for j in (-1,0,1):
                        m.beam('leg','iron',(s*.14,j*.216,.39),(s*.56,j*.381,.098),.053)
        if k=='fish':
            form('tail','blue',(0,.77,.558),(.061,.269,.311))
        if k=='bird':
            form('beak','gold',(0,-1,.683),(.127,.198,.078))


def build(design,lod):
    m=Model(design,lod)
    k=m.kind
    if k not in KINDS:
        raise ValueError('No catalog kit: '+k)
    builder=next(fn for group,fn in [(NETWORK,network),(FACILITY,facility),(PLANT,equipment),
                                      (VEHICLE,vehicle),(ORGANIC,organic)] if k in group)
    builder(m,design['capacity'])
    details(m,design["capacity"])
    m.parts=[p for p in m.parts if p.priority<=lod]
    # Keep local proportions stable across levels and ground free-standing shapes.
    if k in NETWORK|FACILITY:
        if design.get('setting')=='desert':
            m.colors['asphalt']=(.29,.235,.162)
        if design.get('setting')=='coastal':
            m.colors['steel']=(.085,.24,.266)
    floor=min(v[2] for p in m.parts for v in p.vertices)
    stretch=1+(design['seed']%101-50)*.001
    for p in m.parts:
        p.vertices=[(x,y*stretch,z-floor) for x,y,z in p.vertices]
    return m.finish()

def details(m,n):
    """Features in the near view and editable source."""
    b,k=m.box,m.kind
    if k in FACILITY:
        w,d=6+2*n,5+n
        if k in ('fort','campus','courtyard'):
            for s in (-1,1):
                x=s*(w/2-1)
                b('framed opening','wood',(x,-d/2-.054,1.893),(1.46,.155,1.621),1)
                b('glass','light',(x,-d/2-.139,1.886),(1.194,.088,1.361),1)
                for width,height in ((.078,1.392),(1.229,.081)):
                    b('lattice','wood',(x,-d/2-.197,1.88),(width,.072,height),2)
                b('sill','oak',(x,-d/2-.142,1.104),(1.611,.347,.14),2)
                b('lintel','oak',(x,-d/2-.142,2.712),(1.671,.36,.144),2)
                for t in (-1,1):
                    b('quoins','stone',(x+t*.922,-d/2,1.818),(.162,.219,3.18),2)
                for j in range(5):
                    b('rafter','wood',(x,-d/2+.293+j*(d-.586)/4,3.342),(2.49,.158,.172),2)
                if k=='courtyard':
                    for j in range(5 if s>0 else 0):
                        b('pergola','wood',(0,d/2-1.675-j*.354,3.24),(w-3.8,.154,.122),2)
                    b('post','wood',(s*(w/2-2.27),d/2-3.127,1.701),(.183,.18,3.097),2)
            if k=='courtyard':
                m.drum('basin','stone',(0,-d*.191,.489),(.876,.876),.508,12,2)
                m.drum('water','ocean',(0,-d*.191,.747),(.771,.771),.037,12,2)
                m.drum('fountain','chalk',(0,-d*.191,1.061),(.192,.192),.743,10,2)
        if k in ('market','terminal','shelter','hall','shed'):
            height=dict(hall=3.36,shed=4.08).get(k,3)
            top=height+(1.504 if k in ('hall','shed') else 1.26)
            for s in (-1,1):
                for j in range(8):
                    y=(j-3.5)*d/7
                    m.beam('seam','iron' if k=='terminal' else 'wood',
                           (0,y,top),(s*(w/2+.25),y,height),.069,2)
                m.beam('fascia','oak' if k!='terminal' else 'silver',
                       (0,-d/2-.223,top),(s*(w/2+.25),-d/2-.223,height),.164,1)
            b('ridge','iron',(0,0,top),( .149,d+.599,.17),1)
            if k in ('market','terminal'):
                for i in range(12):
                    b('valance',('gold' if i%2 else 'brick') if k=='market' else 'jade',
                      ((i-5.5)*w/12,-d/2-.243,2.816),(w/12-.011,.14,.392),2)
            if k=='terminal':
                for i in range(n):
                    x=(i-(n-1)/2)*w/n
                    b('signboard','navy',(x,-d/2-.319,2.706),(w/n*.8,.14,.754),2)
                    for j in range(4):
                        b('display','led',(x+(j-1.5)*.498,-d/2-.397,2.71),(.36,.026,.237),2)
            if k=='shelter':
                for s in (-1,1):
                    for j in range(7):
                        b('side slat','oak',(s*(w/2-.4),0,.494+j*.273),(.136,d-.75,.236),2)
            if k=='market':
                for j in range(n):
                    x=(j-(n-1)/2)*w/n
                    for i in range(6):
                        m.tuft('produce',['bloom','moss','gold'][i%3],x+(i-2.5)*.293,0,1.29,.164,2)
    if k=='bridge':
        for s in (-1,1):
            x=s*(2+n-.23)
            for y in (-1,1):
                m.beam('brace','steel',(x,0,1.41),(x,y*(9+2*n)*.391,.42),.183,1)
    if k in ('truck','train'):
        l=4.31 if k=='truck' else 6.3
        for s in (-1,1):
            for j in range(2):
                b('pillar','steel',(s*.839,-l*.32+(j-.5)*1.346,1.972),(.098,.105,.656),2)
            if k=='train':
                b('passenger glass','ocean',(s*.896,l*.192,1.981),(.11,3.54,.641),1)
                for j in range(7):
                    b('divider','navy',(s*.954,l*.192+(j-3)*.561,1.963),(.074,.061,.684),2)
                b('stripe','gold',(s*.899,l*.192,1.492),(.125,3.619,.156),2)
            else:
                b('mirror','steel',(s*.961,-1.884,1.996),(.233,.175,.328),2)
        for i in range(5):
            b('grille','iron',(0,-l*.32-.723,.98+i*.123),(.747,.071,.057),2)
        b('bumper','silver',(0,-l*.32-.787,.834),(1.869,.17,.178),1)
    if k=='figure':
        for s in (-1,1):
            form_x=s*.063
            b('eye','iron',(form_x,-.156,1.567),(.038,.023,.026),2)
            m.drum('hand','sand',(s*.423,0,.799),(.065,.082),.122,8,2)
        b('collar','gold',(0,-.17,1.342),(.262,.073,.084),1)
    if k=='quadruped':
        m.beam('tail','wood',(0,.578,.974),(0,1.083,1.279),.111,1)
        b('nose','iron',(0,-.968,1.058),(.146,.091,.096),2)
