"""Purpose-specific commercial, industrial and science-fiction exteriors."""
from math import cos, sin, pi, hypot


def transit(m):
    w,d,h,r = m.w,m.d,m.h,m.rise
    b = m.box
    n = [6,12,18,36][m.lod]
    length = d+1.4
    span = w*.493
    def arc(i,y,z=0):
        t = 2*i/n-1
        return (span*t,y,h+r*(1-t*t)+z)
    b('platform','silver',(0,0,.26),(w,d,.52))
    b('concourse','navy',(0,d*.095,h*.43),(w*.671,d*.61,h*.86))
    front = -d*.21
    b('entrance','ocean',(0,front-.08,1.91),(w*.43,.194,2.811))
    for sign in (-1,1):
        x = sign*span*.91
        for y in (-d*.405,d*.405):
            b('pier','pearl',(x,y,h/2),(.49,.656,h))
        b('girder','steel',(sign*span*.953,0,h-.115),(span*.122,length-.18,.44))
    for i in range(n):
        a,_,z = arc(i,0)
        u,_,v = arc(i+1,0)
        width = hypot(u-a,v-z)
        c,s = (u-a)/width,(v-z)/width
        axes = ((c,0,s),(0,1,0),(-s,0,c))
        center = ((a+u)/2,0,(v+z)/2)
        glazed = abs(i+.5-n/2)<n*.163
        b('canopy','ocean' if glazed else 'pearl',center,(width+.045,length,.237),0,axes)
        if not m.lod:
            continue
        for sign in (-1,1):
            b('arc trim','jade',(center[0],sign*length/2,center[2]),
              (width+.047,.234,.386),1,axes)
        if m.lod>=2:
            b('arc light','led',(center[0],-length/2-.121,center[2]),
              (width+.014,.054,.091),2,axes)
        if m.lod==3:
            if glazed:
                for end in (-1,1):
                    b('skylight rail','steel',(a,end*length*.245,z+.141),
                      (.079,length*.49,.077),0,axes)
            for j in range(-2,3):
                y = j*d*.217
                b('arch rib','silver',(center[0],y,center[2]),(width+.04,.158,.367),0,axes)
                if i%2==0:
                    m.beam('truss','steel',arc(i,y,-.11),arc(i+1,y,-.709),.078)
                else:
                    m.beam('truss','steel',arc(i,y,-.709),arc(i+1,y,-.11),.078)
                m.beam('bottom chord','steel',arc(i,y,-.709),arc(i+1,y,-.709),.11)
            if i%3==0:
                b('standing seam','steel',(a,0,z+.106),(.083,length,.091),0,axes)
    if not m.lod:
        return
    # The platform edge and central approach must read from above.
    b('fascia','navy',(0,-d/2,.298),(w+.06,.126,.375),2)
    b('edge light','led',(0,-d/2-.079,.382),(w*.933,.05,.066),2)
    b('stair','steel',(0,-d/2-.382,.17),(w*.368,.85,.34),2)
    b('tread','silver',(0,-d/2-.961,.085),(w*.392,.411,.17),2)
    for sign in (-1,1):
        x = sign*w*.32
        b('pylon','navy',(x,-d*.455,1.983),(.831,.628,3.055),3)
        b('route marker','jade',(x,-d*.455,3.39),(.97,.728,.842),3)
        b('marker light','led',(x,-d*.455-.362,3.39),(.628,.095,.179),3)
        if m.lod==3:
            for j in range(5):
                b('timetable','led' if j%2 else 'gold',
                  (x,-d*.455-.318,2.62-j*.172),(.564-j*.043,.048,.063))
    b('portal','pearl',(0,front-.67,3.547),(w*.55,1.48,.302))
    b('wayfinding','navy',(0,front-1.311,3.955),(w*.34,.19,.67))
    for j in range(-3,4):
        b('door frame','silver',(w*.071*j,front-.201,1.975),(.127,.164,2.919),1)
        b('route','led' if j%2 else 'gold',(j*w*.042,front-1.422,3.959),
          (w*.029,.042,.208),2)
    for sign in (-1,1):
        b('safety line','gold',(w*.47*sign,0,.525),(.299,d,.031))
        for j in (-1,1):
            x,y = sign*.91*span,j*d*.405
            b('pier foot','steel',(x,y,.88),(.79,.923,.72),3)
            m.beam('cantilever','silver',(x,y,h*.69),arc(n*.77 if sign>0 else n*.23,y),.248,3)
            b('strip','led',(x,y-.333,h*.562),(.127,.054,h*.603),3)
            b('ticket kiosk','jade',(sign*w*.272,j*d*.321,1.446),(.898,.671,1.852),4)
            b('schedule','navy',(sign*w*.272,j*d*.321-.342,1.807),(.707,.085,.692),4)
        b('glass side','blue',(sign*w*.336,d*.095,2.28),(.126,d*.568,2.965),2)
        for j in range(-3,4):
            b('side fin','pearl',(sign*w*.338,d*(.095+j*.092),2.334),(.287,.106,3.492),6)
        if m.lod==3:
            for j in range(3):
                x = sign*w*.39
                y = (j-1)*d*.25
                b('seat','sand',(x,y,1.029),(.541,1.941,.149))
                b('bench','steel',(x,y,.749),(.34,1.558,.45))
                b('bench back','sand',(x-sign*.253,y,1.32),(.123,1.945,.685))
                b('guidance','led',(sign*w*.482,y,.28),(.121,1.959,.125))
            for j in range(9):
                b('paving','asphalt',(sign*w*.39,(j-4)*d/9,.521),(w*.11,.042,.014))
            for j in range(4):
                b('door handle','silver',(sign*(.26+j*w*.051),front-.215,1.907),(.064,.158,.633))


def dome(m):
    w,d,h,r = m.w,m.d,m.h,m.rise
    b = m.box
    n = [8,12,20,40][m.lod]
    bands = [2,4,6,12][m.lod]
    lab = m.kind=='future_research'
    trim = 'jade' if lab else 'sand'
    def ring(t,i,extra=0):
        angle = 2*pi*i/n
        return ((w/2+extra)*cos(t)*cos(angle),(d/2+extra)*cos(t)*sin(angle),
                h+(r+extra)*sin(t))
    m.drum('pressure base','steel',(0,0,h/2),(w/2,d/2),h,n)
    for j in range(bands):
        t = j*pi/(2*bands)
        u = (j+1)*pi/(2*bands)
        for i in range(n):
            points = [ring(t,i),ring(t,i+1)]
            if j==bands-1:
                points.append((0,0,h+r))
            else:
                points.extend([ring(u,i+1),ring(u,i)])
            color = 'ocean' if (lab and i%5 in (1,2)) or j==bands-1 else 'pearl'
            m.add('dome',color,points,[tuple(range(len(points)))])
            if m.lod==3 and i%5==0:
                m.beam('meridian','silver',ring(t,i,.043),ring(u,i,.043),.149)
    y = -d/2
    b('airlock','pearl',(0,y,1.46),(3.66,2.468,2.92))
    b('entrance','navy',(0,y-1.221,1.209),(2.139,.092,2.418))
    if not m.lod:
        return
    for level,color,thick,p in ((.105,'silver',.21,1),(.555,'blue',.319,0),
                                  (.758,trim,.081,1),(.971,'steel',.09,0)):
        m.drum('belt',color,(0,0,h*level),(w/2+.083,d/2+.083),h*thick,n,p)
    for sign in (-1,1):
        b('beacon','led',(sign*1.242,y-1.22,1.478),(.113,.147,2.629),1)
        b('service pod',trim,(sign*w*.452,0,h*.38),(w*.245,d*.364,h*.76),1)
        b('vent','navy',(sign*w*.542,0,h*.433),(w*.073,d*.245,h*.311),2)
        for j in range(-3,4):
            b('louver','silver',(sign*w*.58,j*d*.037,h*.433),(.117,.089,h*.345),5)
    b('visor',trim,(0,y-1.04,2.717),(4.024,1.19,.217),1)
    b('seal','led',(0,y-1.281,1.201),(.079,.054,2.401),2)
    if m.lod>=2:
        for i in range(n):
            x,a,_ = ring(0,i,.116)
            b('buttress','pearl',(x,a,h*.51),(.325,.326,h*.952),3)
        m.drum('oculus',trim,(0,0,h+r-.122),(.119*w,.119*d),.296,n,2)
        m.drum('lens','led',(0,0,h+r+.076),(.088*w,.088*d),.183,n,2)
        if lab:
            x = w*.465
            b('sensor mast','steel',(x,0,h*.923),(.186,.186,h*1.477),2)
            for j in range(3):
                m.drum('array','led' if j==2 else 'silver',(x,0,h*(1.48+j*.093)),
                       (.73,.73),.194,12,2)


def factory(m):
    w,d,h,r = m.w,m.d,m.h,m.rise
    b = m.box
    b('hall','silver',(0,0,h/2),(w,d,h))
    n = 4+m.variant
    pitch = w/n
    for i in range(n):
        x = -w/2+i*pitch
        m.prism('sawtooth','steel',[(x,h),(x+pitch,h),(x+pitch,h+r)],0,d)
        b('clerestory','ocean',(x+pitch,0,h+r*.51),(.074,d-.07,r*.882))
        if m.lod:
            length = hypot(pitch,r)
            c,s = pitch/length,r/length
            b('roof sheet','pearl',(x+pitch/2,0,h+r*.5),(length+.21,d+.519,.168),0,
              ((c,0,s),(0,1,0),(-s,0,c)))
            for j in range(5):
                b('divider','steel',(x+pitch,(j-2)*d*.198,h+r/2),(.126,.125,r),5)
    y = -d/2
    for j in (-1,0,1):
        x = j*w*.29
        b('entrance','steel',(x,y-.052,2.417),(w*.226,.157,4.834))
        if m.lod:
            b('awning','gold',(x,y-.64,4.996),(w*.251,1.349,.277))
            for i in range(8):
                b('roller','asphalt',(x,y-.151,.346+i*.544),(w*.22,.071,.059),3)
            for sign in (-1,1):
                b('guard','gold',(x+sign*w*.128,y-.713,.786),(.235,.238,1.572),2)
    if m.lod:
        b('ribbon','blue',(0,y-.072,h*.817),(w-.259,.157,h*.163))
        for sign in (-1,1):
            b('ribbon','blue',(sign*w/2,0,h*.685),(.186,d-.113,h*.242))
            for j in range(9):
                b('column','steel',(sign*w/2,(j-4)*d*.123,h/2),(.412,.288,h),2)
        for j in range(13):
            b('column','steel',((j-6)*w*.081,y-.134,h*.833),(.201,.163,h*.321),2)
        for j in range(2):
            x = w*.334-j*2
            m.drum('exhaust','iron',(x,d*.357,h+1.842),(.666,.666),4.294,12,1)
            for i in range(3):
                m.drum('warning','clay',(x,d*.357,h+3+i*.406),(.695,.695),.222,12,4)
        if m.lod==3:
            for j in range(60):
                b('cladding','pearl',((j-29.5)*w/60,d/2,h/2),(.041,.094,h))
            for j in range(n):
                for i in range(9):
                    x = -w/2+(j+i/9)*pitch
                    b('roof seam','steel',(x,0,h+r*i/9+.092),(.06,d+.423,.05))


def tower(m):
    b,w,d,h,k = m.box,m.w,m.d,m.h,m.kind
    eco = k=='future_arcology'
    flat = k=='modern_apartment'
    care = k=='modern_hospital'
    color = 'jade' if eco or care else 'sand' if flat else 'silver'
    floors = max(3,round(h/3.14))
    if eco:
        floors = 10
    level = h/floors
    tiers = 5 if eco else 1
    for t in range(tiers):
        f = 1-t*.137
        x,y = w*f,d*f
        base = h*t/tiers
        b('tier','blue' if not flat else 'pearl',(0,0,base+h/(2*tiers)),(x,y,h/tiers))
        b('cornice',color,(0,0,base+h/tiers-.143),(x+.58,y+.58,.316))
        if not m.lod:
            continue
        for j in range(floors//tiers):
            z = base+(j+.5)*level
            b('slab','pearl',(0,0,z-level*.424),(x+.271,y+.271,.344),1)
            for sign in (-1,1):
                if j+t or sign>0:
                    b('ribbon','navy' if flat else 'ocean',(0,sign*y/2,z),
                      (x*.928,.189,level*.578),1)
                b('ribbon','ocean',(sign*x/2,0,z),(.184,y*.904,level*.613),2)
                if flat and j:
                    a = sign*x*.264
                    b('balcony','snow',(a,-y/2-.578,z-level*.379),(x*.357,1.332,.18),2)
                    b('railing','ocean',(a,-y/2-1.16,z-level*.215),(x*.354,.109,level*.311),2)
                    if m.lod==3:
                        for i in range(8):
                            b('rail','steel',(a+(i-3.5)*x*.049,-y/2-1.221,z-level*.215),
                              (.058,.058,level*.357))
                if m.lod==3:
                    for i in range(7):
                        b('light strip','led' if eco else 'silver',
                          (sign*(x/2+.104),(i-3)*y*.124,z),(.068,.073,level*.623))
        for sign in (-1,1):
            for j in range(-3,4):
                if abs(j)>=2 or t or sign>0:
                    b('fin',color,(j*x*.154,sign*(y/2+.079),base+h/(tiers*2)),
                      (.152,.286,h/tiers),3)
            if eco:
                b('sky garden','fern',(sign*x*.424,0,base+h/tiers+.102),(.976,y*.747,.275),4)
                for j in range(6):
                    m.tuft('tree','pine' if j%2 else 'moss',sign*x*.43,(j-2.5)*y*.114,
                           base+h/tiers+.174,.791,8)
    y = -d/2
    b('entrance','navy',(0,y-.187,1.262),(w*.32,.404,2.524))
    b('canopy',color,(0,y-.989,2.647),(w*.426,2.21,.261))
    if not m.lod:
        return
    for sign in (-1,1):
        b('pillar','pearl',(sign*w*.182,y-1.71,1.32),(.239,.241,2.64))
        b('door','led' if eco else 'ocean',(sign*w*.07,y-.398,1.18),(w*.124,.075,2.36))
        if not eco:
            b('spine','pearl',(sign*w*.393,y-.179,h*.473),(.51,.391,h*.946),2)
    if m.lod>=2 and not eco:
        for sign in (-1,1):
            for j in range(-4,5):
                b('vertical reveal','steel',(sign*(w/2+.133),j*d*.111,h*.498),
                  (.179,.112,h*.984),4)
            for floor in range(1,floors):
                z = (floor+.49)*level
                for i in range(-2,3):
                    b('mullion','silver',(i*w*.146,sign*(d/2+.108),z),
                      (.093,.143,level*.686),5)
                if m.lod==3:
                    for i in range(8):
                        x = (i-3.5)*w*.114
                        if care and floor==1 and abs(x)<2:
                            continue
                        b('pane','blue' if (i+floor)%3 else 'ocean',
                          (x,sign*(d/2+.096),z),(.105*w,.056,.559*level))
            if m.lod==3:
                for j in range(2):
                    a = sign*w*.285
                    y0 = d*(j-.5)*.332
                    b('air handler','silver',(a,y0,h+.415),(w*.139,d*.224,.834))
                    m.drum('fan','navy',(a,y0,h+.841),(.652,.652),.054,16)
                    for i in range(6):
                        b('fan guard','pearl',(a+(i-2.5)*.188,y0,h+.891),(.063,1.18,.051))
        if care:
            for j in range(4):
                b('screen','jade',((j-1.5)*w*.228,y-.08,h*.937),
                  (w*.223,.226,.358),4)
    if care:
        b('clinic','snow',(0,y-.261,level*1.61),(3.581,.824,3.52))
        for dx,dz in ((2.48,.794),(.794,2.48)):
            b('cross','red',(0,y-.694,level*1.61),(dx,.122 if dx>1 else .157,dz))
        for sign in (-1,1):
            b('wing','pearl',(sign*w*.376,y-.716,1.77),(w*.231,2.246,3.54))
            b('bay','blue',(sign*w*.376,y-1.846,1.61),(w*.189,.113,3.22))
    b('penthouse','steel',(0,0,h+.643),(w*.285,d*.253,1.33),1)
    for i in range(6):
        b('grille','silver',((i-2.5)*w*.041,0,h+1.337),(.167,d*.239,.157),4)
    if not flat:
        b('spire','silver',(0,0,h+1.763),(.19,.19,3.52),1)
        b('tip','led',(0,0,h+3.513),(.254,.254,.287),1)


def build(m):
    {'arched':transit, 'dome':dome, 'sawtooth':factory, 'terraced':tower, 'flat':tower}[
        m.design['roof_type']](m)
