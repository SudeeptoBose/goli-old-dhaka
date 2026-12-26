from geo import *
R=lambda a,b:rng.uniform(a,b)
pick=lambda L:L[rng.integers(len(L))]
SKIN=['#5b3a26','#6d4630','#7a5038','#83583c']; CLOTHC=['#d7263d','#f46036','#2e294e','#1b998b','#e9c46a','#f1faee','#3a86ff','#8338ec','#ff006e','#577590','#f8f4e3','#90be6d']
def person(f,pose='stand',top=None,low=None,skin=None,saree=False,cap=False,k=0,hand=None):
    """f stands at the feet, facing +d"""
    s=skin or pick(SKIN); t=top or pick(CLOTHC); l=low or pick(['#23395b','#40434e','#5c4742','#6b705c','#1d3557','#7f5539']); q=R(-.03,.03)
    hip=.92; dz=0
    if pose=='sit': dz=-.46
    if pose=='squat': dz=-.62
    H=hip+dz
    if saree or pose=='stand' and l=='lungi':
        c=t if saree else pick(['#264653','#7b2d26','#386641','#3d405b'])
        tube(f,[(0,0,.06),(0,0,.45),(0,0,H),(0,0,H+.1)],[(.17,.14),(.16,.13),(.17,.13),(.15,.11)],c,CLOTH,k,10)
        for x in(-.08,.08): ball(f,(x,.05,.04),(.045,.12,.035),s,FLAT,k,6)
    else:
        for x in(-.09,.09):
            if pose=='stand': P=[(x,0,H),(x*1.1,.03+q*x*10,.48),(x*1.2,-.02+(.12 if x>0 else -.1),.07)]
            elif pose=='ride': P=[(x,0,H),(x*1.3,.36,H-.12+(.12 if x>0 else -.04)),(x*1.3,.28,H-.55+(.12 if x>0 else -.04))]
            else: P=[(x,0,H),(x*1.5,.42,H+(.02 if pose=='sit' else .22)),(x*1.4,.36 if pose=='sit' else .22,.07)]
            tube(f,P,[.085,.062,.045],l,CLOTH,k,7); ball(f,(P[2][0],P[2][1]+.06,P[2][2]-.02),(.045,.12,.04),'#2b2118',FLAT,k,6)
    lean={'stand':0,'sit':.05,'squat':.12,'ride':.16}[pose]
    tube(f,[(0,0,H-.05),(0,lean*.4,H+.22),(0,lean*.9,H+.46),(0,lean,H+.56)],[(.15,.11),(.155,.105),(.19,.105),(.09,.07)],t,CLOTH,k,10)
    hd=(0,lean+.03,H+.74); tube(f,[(0,lean,H+.5),(0,lean+.02,H+.64)],.05,s,FLAT,k,7)
    ball(f,hd,(.078,.095,.115),s,FLAT,k,10); ball(f,(0,hd[1]-.02,hd[2]+.03),(.086,.1,.11),'#16110f' if not cap else '#f3f1ea',FLAT,k,10)
    if saree:
        ball(f,(0,hd[1]-.03,hd[2]+.02),(.1,.11,.125),t,CLOTH,k,10); quad(f,[(-.16,-.12,H+.5),(.16,-.12,H+.5),(.2,-.17,H-.3),(-.12,-.15,H-.3)],t,CLOTH,k)
    for x in(-1,1):
        sh=(x*.2,lean*.9,H+.45)
        if pose=='ride': e=(x*.27,lean+.22,H+.28); w=(x*.24,lean+.5,H+.2)
        elif hand=='up' : e=(x*.3,.12,H+.42); w=(x*.18,.3,H+.75)
        elif hand=='cup' and x>0: e=(x*.27,.1,H+.2); w=(x*.1,.27,H+.42)
        elif hand=='work' or pose!='stand': e=(x*.27,.12,H+.18); w=(x*.13,.36,H+.16)
        else: e=(x*.26,.02,H+.18); w=(x*.24,.1,H-.06)
        tube(f,[sh,((sh[0]+e[0])/2,(sh[1]+e[1])/2,(sh[2]+e[2])/2),e],[.058,.055,.045],t,CLOTH,k,6); tube(f,[e,w],[.038,.03],s,FLAT,k,6); ball(f,w,.042,s,FLAT,k,6)
        if hand=='cup' and x>0: tube(f,[(w[0],w[1]+.03,w[2]),(w[0],w[1]+.03,w[2]+.07)],.028,'#c58b4a',FLAT,k,7)

def wheel(f,p,r=.35,k=0):
    ring(f,p,r,.018,'#1b1b1d','a',FLAT,k,28,6); ring(f,p,r-.025,.01,'#b9bcc2','a',METAL,k,28,4)
    for i in range(16):
        t=i*np.pi/8; tube(f,[p,(p[0],p[1]+math.cos(t)*(r-.02),p[2]+math.sin(t)*(r-.02))],.004,'#c9ccd2',METAL,k,3,False)
    tube(f,[(p[0]-.05,p[1],p[2]),(p[0]+.05,p[1],p[2])],.03,'#8d99ae',METAL,k,7)
HOODS=[('#e63946','#ffd166','#118ab2'),('#0077b6','#ffba08','#e63946'),('#2a9d8f','#ff006e','#ffd60a'),('#7209b7','#4cc9f0','#ffd166')]
def rickshaw(f,hood=0,up=True,puller=True,rider=False,k=0,wheels=True):
    a,b,c=HOODS[hood]
    if wheels: wheel(f,(0,1.12,.35),.35,k); wheel(f,(-.47,-.42,.35),.35,k); wheel(f,(.47,-.42,.35),.35,k)
    fr='#1f6f50'; T=lambda *P,r=.016,c=fr:tube(f,P,r,c,METAL,k,6)
    T((0,1.12,.35),(0,1.0,.72),(0,.93,1.0)); T((0,.97,.8),(0,.45,.38)); T((0,.97,.86),(0,.42,.84)); T((0,.42,.84),(0,.45,.38)); T((0,.45,.38),(0,-.42,.35)); T((-.47,-.42,.35),(.47,-.42,.35),r=.02)
    T((-.28,.8,1.04),(-.1,.93,1.02),(.1,.93,1.02),(.28,.8,1.04),c='#c9ccd2'); box(f,-.09,.09,.3,.55,.86,.92,'#3b2417',FLAT,k)
    for x in(-.28,.28):
        for i in range(5): tube(f,[(x,.8,1.03),(x+R(-.04,.04),.78+R(-.03,.03),.86)],.005,pick([a,b,c,'#fff']),FLAT,k,3)
    ball(f,(.12,.98,1.05),.04,'#d9d9d9',METAL,k,8)
    # body: painted tin and seat
    box(f,-.42,.42,-.62,-.05,.42,.52,a,FLAT,k); box(f,-.42,.42,-.62,-.12,.72,.84,b,CLOTH,k); box(f,-.42,.42,-.68,-.58,.5,1.28,c,CLOTH,k); box(f,-.4,.4,-.1,-.06,.42,.74,b,FLAT,k); box(f,-.36,.36,-.05,.3,.38,.42,'#8d99ae',METAL,k)
    for x in(-.44,.44):
        box(f,x-.02,x+.02,-.64,-.08,.5,1.0,a,FLAT,k)
        for i in range(4): ball(f,(x*1.03,-.56+i*.14,.76),.05,pick([b,c,'#fff']),FLAT,k,6)
        t=np.linspace(np.pi*.15,np.pi*.95,8); tube(f,[(x*1.12,-.42+math.cos(q)*.38,.33+math.sin(q)*.42) for q in t],.022,b,FLAT,k,5)
    tex(f.at(0,-.69,0,np.pi),-.4,.4,.42,.92,0,'rick',k=k)
    if up:
        n=7; pr=[(-.62,1.2),(-.72,1.45),(-.66,1.72),(-.42,1.9),(-.1,1.93),(.12,1.84),(.2,1.7)]
        for i in range(6):
            y0,z0=pr[i];y1,z1=pr[i+1]; cc=[a,b,c][i%3]; quad(f,[(-.5,y0,z0),(.5,y0,z0),(.5,y1,z1),(-.5,y1,z1)],cc,CLOTH,k); tube(f,[(-.5,y0,z0),(.5,y0,z0)],.012,b,FLAT,k,4)
        for x in(-.5,.5):
            P=[(x,y,z) for y,z in pr]
            for i in range(6): soup(f(np.array([[P[i],P[i+1],(x,-.35,1.15)]])),np.zeros((1,3,2)),[b,a,c][i%3],CLOTH,k)
        for i in range(9): ball(f,(-.48+i*.12,.21,1.66),.035,pick([a,b,c,'#ffffff']),FLAT,k,5)
    if puller: person(f.at(0,.38,.02),'ride',pick(['#f1faee','#8ecae6','#e9c46a']),'#40434e',k=k,cap=False)
    if rider: person(f.at(0,-.36,.37),'sit',a,saree=True,k=k)

PAL=dict(conch=['#fffaf0','#f7ede2','#fff1e6','#ffe5d9'],kite=['#e63946','#ffbe0b','#3a86ff','#8338ec','#06d6a0','#ff006e','#ffffff'],store=['#e63946','#ffd60a','#0077b6','#2a9d8f','#f77f00','#fff'],sweet=['#fff8e7','#f4a259','#8c2f1b','#ffe066','#f7ede2'],puja=['#d4a017','#b8860b','#ff7b00','#ffd000','#c1121f'],card=['#c2185b','#ffd1dc','#d4a017','#a3131b','#f2f0e8'],cloth=['#d7263d','#7209b7','#1b998b','#f4a261','#3a0ca3','#ff006e','#ffd166'],book=['#264653','#e76f51','#e9c46a','#2a9d8f','#f1faee','#8d0801'],sound=['#111318','#1c1f26','#2b2f38'],music=['#7f4f24','#936639','#b08968','#a4161a'],tailor=['#457b9d','#a8dadc','#e63946','#f1faee','#6d597a','#355070'],phone=['#ffffff','#0a58ca','#111','#ffb703'],gold=['#ffd166','#e0a526','#c1121f'],tea=['#d62828','#fcbf49','#eae2b7'])
def shelves(f,a0,a1,d,z0,z1,kind,dep=.28,rows=None):
    """goods on boards, seen from +d"""
    P=PAL[kind]; rows=rows or max(2,int((z1-z0)/.36)); dz=(z1-z0)/rows
    for r in range(rows):
        z=z0+r*dz; box(f,a0,a1,d,d+dep,z-.025,z,'#6b4a2f',WOOD); a=a0+.03
        while a<a1-.08:
            w=R(.07,.2) if kind not in('cloth','book') else (R(.22,.32) if kind=='cloth' else R(.025,.05)); w=min(w,a1-a-.01); h=R(.45,.88)*dz; c=pick(P)
            if kind in('conch','puja','sweet') and w<.17: ball(f,(a+w/2,d+dep*.55,z+w*.5),(w*.48,w*.6,w*.5),c,FLAT,n=6)
            elif kind=='cloth':
                for j in range(int(dz/.055)-1): box(f,a,a+w-.02,d+.02,d+dep,z+j*.055,z+j*.055+.05,pick(P),FLAT)
            elif kind=='store' and w<.13: tube(f,[(a+w/2,d+dep*.6,z),(a+w/2,d+dep*.6,z+h)],w*.45,c,FLAT,n=7)
            else: box(f,a,a+w-.012,d+.02,d+dep*R(.75,1),z,z+h,c,FLAT)
            a+=w+R(.0,.02)
def garland(f,p,q,sag,c,n=26,r=.035,k=1):
    for i in range(n): t=i/(n-1); ball(f,(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,p[2]+(q[2]-p[2])*t-4*sag*t*(1-t)),r,pick(c),FLAT,k,5)
def kite_shape(f,p,s,c,c2,k=0,d=0):
    a,_,z=p; y=p[1]
    for sg,cc in((-1,c),(1,c2)): soup(f(np.array([[(a,y,z+s),(a+sg*s,y,z),(a,y,z-s)]])),np.zeros((1,3,2)),cc,FLAT,k)
    soup(f(np.array([[(a,y+.01,z-s*.75),(a+s*.22,y+.01,z-s*1.2),(a-s*.22,y+.01,z-s*1.2)]])),np.zeros((1,3,2)),c2,FLAT,k)

def shop(f,a0,a1,h,kind,lit=TUBE,shut=False,batt=False):
    """a shop room behind the wall, opening a0..a1 up to h"""
    w=a1-a0
    if shut:
        quad(f,[(a0,-.12,.12),(a1,-.12,.12),(a1,-.12,h),(a0,-.12,h)],pick(['#5a7d9a','#6b8f71','#8a8d91','#a5673f']),SHUT); return
    D=-2.3; wc=pick(['#cfe3d8','#e8dcc0','#c9d9e8','#e7c9b5'])
    quad(f,[(a0,D,.15),(a1,D,.15),(a1,D,h+.1),(a0,D,h+.1)],wc,PLASTER); quad(f,[(a0,0,.15),(a0,D,.15),(a0,D,h+.1),(a0,0,h+.1)],wc,PLASTER); quad(f,[(a1,0,.15),(a1,D,.15),(a1,D,h+.1),(a1,0,h+.1)],wc,PLASTER)
    quad(f,[(a0,0,h+.1),(a1,0,h+.1),(a1,D,h+.1),(a0,D,h+.1)],'#e8e4da',PLASTER); quad(f,[(a0,.05,.15),(a1,.05,.15),(a1,D,.15),(a0,D,.15)],'#8d8478',ROOF); quad(f,[(a0,.05,0),(a1,.05,0),(a1,.05,.15),(a0,.05,.15)],'#77706a',ROOF)
    shelves(f,a0+.1,a1-.1,D+.02,.7,h-.1,kind)
    g=f.at(a0+.02,0,0,-np.pi/2); shelves(g,.35,2.1,0,.6,h-.2,kind,.22); g=f.at(a1-.02,0,0,np.pi/2); shelves(g,-2.1,-.35,0,.6,h-.2,kind,.22)
    I=np.array(lit)*2.4
    tube(f,[(a0+w*.25,-1,h-.03),(a0+w*.75,-1,h-.03)],.022,np.clip(np.array(lit)*.3+.75,0,1),EMIT,n=6); LAMPS.append([*f(np.array([(a0+a1)/2,-.9,h-.2])),*I,0])
    if batt: lamp((a0+w*.4,-.5,1.12),AMBER*.55,1,.035,f)
    if kind in('sweet','gold','phone','conch'):
        box(f,a0+.1,a1-.55,-.62,-.12,.15,.55,pick(['#7f4f24','#1d3557','#8c2f1b']),WOOD); shelves(f,a0+.12,a1-.57,-.6,.58,1.0,kind,.42,2)
        for x in(a0+.1,a1-.55): tube(f,[(x,-.12,.55),(x,-.12,1.05)],.012,'#c9ccd2',METAL,n=4)
        tube(f,[(a0+.1,-.12,1.05),(a1-.55,-.12,1.05)],.014,'#c9ccd2',METAL,n=4)
        if kind=='sweet':
            for i in range(3): lathe(f,(a0+.35+i*.42,.15,.62),[(0,.0),(.17,.02),(.2,.12),(.21,.13)],'#b9bcc2',METAL); [ball(f,(a0+.35+i*.42+R(-.12,.12),.15+R(-.12,.12),.72+R(0,.05)),.035,pick(PAL['sweet']),FLAT,n=5) for _ in range(28)]
            box(f,a0+.1,a1-.6,-.05,.36,.15,.62,'#8c2f1b',WOOD)
    elif kind=='tailor':
        box(f,a0+.3,a0+1.3,-1.0,-.45,.7,.76,'#7f5539',WOOD); [tube(f,[(x,y,.15),(x,y,.7)],.02,'#222',METAL,n=4) for x in(a0+.35,a0+1.25) for y in(-.95,-.5)]; box(f,a0+.6,a0+1.0,-.8,-.68,.76,1.02,'#111',METAL); person(f.at(a0+.8,-1.25,.15,0),'sit',hand='work'); lamp((a0+.8,-.6,1.5),WARM*.8,0,.04,f)
    else:
        box(f,a0+.15,a1-.6,-.75,-.25,.15,.85,pick(['#7f4f24','#386641','#1d3557']),WOOD); shelves(f,a0+.17,a1-.62,-.72,.88,1.12,kind,.4,1)
    if kind!='tailor': person(f.at(a1-.75,-1.25,.15,R(-.4,.4)),'stand' if rng.random()<.5 else 'stand',hand=pick([None,'work']))
    # things hanging in the doorway and piled on the step
    if kind=='kite':
        for i in range(int(w*9)): kite_shape(f,(R(a0,a1),R(-.35,.22),R(h-1.0,h+.05)),R(.16,.26),pick(PAL['kite']),pick(PAL['kite']),1)
        for i in range(16): kite_shape(f,(R(a0,a1),D+.35+R(0,.1),R(1,h-.2)),.3,pick(PAL['kite']),pick(PAL['kite']))
        for i in range(6): x=a0+.25+i*.17; tube(f,[(x,.18,.2),(x,.18,.55)],.02,'#b08968',WOOD,n=5); tube(f,[(x,.18,.28),(x,.18,.47)],.06,pick(PAL['kite']),FLAT,n=8)
    if kind=='store':
        for i in range(int(w/.13)):
            x=a0+.08+i*.13; cc=pick(PAL['store'])
            for j in range(6): box(f,x,x+.1,.02,.05,h-.18-j*.15,h-.05-j*.15,cc,FLAT,1)
        for i in range(4): x=a0+.25+i*.42; lathe(f,(x,.32,.0),[(0,0),(.2,.02),(.23,.2),(.2,.42),(.17,.45),(0,.4)],'#c2a878',CLOTH); lathe(f,(x,.32,.4),[(.17,0),(.09,.07),(0,.1)],pick(['#e9c46a','#c1440e','#f1faee','#6a994e']),FLAT)
        for i in range(24): t=R(0,6.28); tube(f,[(a1-.25+math.cos(t)*.05,.12,h-.35-i*.02),(a1-.25+math.cos(t)*.13,.12+math.sin(t)*.1,h-.42-i*.02)],.018,'#ffd60a',FLAT,1,5)
    if kind in('puja','conch'):
        for i in range(int(w/.2)): x=a0+.12+i*.2; garland(f,(x,.05,h),(x,.05,h-R(.5,.95)),0,pick([['#ff7b00','#ffa200'],['#ffd000'],['#fff','#d00000']]),16,.032)
    if kind=='puja':
        for i in range(9): lathe(f,(a0+.2+i*.24,.22,.1),[(0,0),(.08,.0),(.11,.09),(.06,.17),(.09,.21)],pick(['#d4a017','#b87333']),METAL,n=9)
    if kind=='music':
        for i in range(5): g=f.at(a0+.3+i*.42,.0,h-.42,R(-.5,.5)); tube(g,[(-.24,0,0),(-.12,0,0),(.12,0,0),(.24,0,0)],[.11,.15,.15,.11],pick(PAL['music']),WOOD,1,10); tube(g,[(0,0,.14),(0,0,.42)],.006,'#222',FLAT,1,3)
        for i in range(4): lathe(f,(a0+.3+i*.4,.25,.02),[(0,0),(.14,.02),(.17,.15),(.14,.3),(0,.31)],pick(PAL['music']),WOOD)
    if kind=='sound':
        for i in range(3):
            x=a0+.05+i*.62
            for j in range(3 if i!=1 else 2):
                z=.02+j*.66; box(f,x,x+.56,.05,.45,z,z+.64,'#15171c',FLAT)
                for q,r in((.2,.18),(.48,.1)): tube(f,[(x+.28,.45,z+q),(x+.28,.47,z+q)],[r,r*.92],'#3b3f4a',METAL,n=14); ball(f,(x+.28,.46,z+q),(r*.35,.03,r*.35),'#c9ccd2',METAL,n=7)
    if kind=='cloth':
        for i in range(int(w/.4)):
            x=a0+.05+i*.4; drape(f,x,x+.36,.12,h,1.0,pick(PAL['cloth']))
    if kind=='tailor':
        for i in range(4): x=a0+.4+i*.5; g=f.at(x,.05,h-.75); tube(g,[(0,0,0),(0,0,.35),(0,0,.6)],[(.2,.06),(.21,.06),(.17,.05)],pick(PAL['tailor']),CLOTH,1,8); [tube(g,[(s*.17,0,.55),(s*.3,0,.2)],[.06,.05],pick(PAL['tailor']),CLOTH,1,6) for s in(-1,1)]
def drape(f,a0,a1,d,ztop,L,c,k=1,tx='saree'):
    n,m=7,9; x,y,w,h=ATLAS[tx]; A=np.linspace(a0,a1,n); Z=np.linspace(0,1,m); P=np.zeros((n,m,3)); uv=np.zeros((n,m,2)); ph=R(0,6)
    for i in range(n):
        for j in range(m): P[i,j]=(A[i]+(a0+a1)/2*0,d+math.sin(i*1.7+ph)*.045*(.3+Z[j]),ztop-Z[j]*L); uv[i,j]=(x+2+i/(n-1)*(w-4),y+2+Z[j]*(h-4))
    grid(f(P),uv,c,TEX,k)

def window(f,a,z,w,h,style,wc,lit=0,arch=False,inside='#1a1612'):
    b=[(a,-.9,z),(a+w,-.9,z),(a+w,-.9,z+h),(a,-.9,z+h)]
    quad(f,b,WARM*.5+np.array([.45,.4,.3]) if lit==1 else (TUBE*.9 if lit==2 else inside),EMIT if lit else FLAT)
    for x in(a,a+w): quad(f,[(x,-.2,z),(x,-.9,z),(x,-.9,z+h),(x,-.2,z+h)],'#6d6457',PLASTER)
    if lit: LAMPS.append([*f(np.array([a+w/2,-.3,z+h*.6])),*((WARM if lit==1 else TUBE)*.35),0])
    if lit and rng.random()<.6: drape(f,a+.02,a+w*R(.35,.6),-.3,z+h,h,pick(CLOTHC))
    n=int(w/.12)
    for i in range(1,n): x=a+i*w/n; tube(f,[(x,-.07,z),(x,-.07,z+h)],.008,'#22252b',METAL,n=4)
    for i in(.33,.66): tube(f,[(a,-.07,z+h*i),(a+w,-.07,z+h*i)],.009,'#22252b',METAL,n=4)
    if style=='old':
        hh=h-(w/2 if arch else 0)
        for s in(0,1):
            op=R(.3,2.6); g=f.at(a+w*s,.0,0,(op if s==0 else np.pi-op)); L=w/2; box(g,0,L,-.015,.015,z,z+hh,wc,WOOD)
            for i in range(int(hh/.09)): box(g,.05,L-.05,-.022,.022,z+.04+i*.09,z+.07+i*.09,col(wc)*.8,WOOD)
    else:
        box(f,a-.05,a+w+.05,-.05,.03,z-.06,z,wc,FLAT)
def rail(f,a0,a1,d,z,c='#20242b',style=0):
    tube(f,[(a0,d,z+.92),(a1,d,z+.92)],.022,c,METAL,n=5); tube(f,[(a0,d,z+.08),(a1,d,z+.08)],.014,c,METAL,n=4); n=max(2,int((a1-a0)/.13))
    for i in range(n+1):
        x=a0+(a1-a0)*i/n; tube(f,[(x,d,z+.05),(x,d,z+.92)],.009,c,METAL,n=4)
        if style and i<n: ring(f,(x+(a1-a0)/n/2,d,z+.62),.05,.007,c,'d',METAL,n=10,rn=3)
def balcony(f,a0,a1,z,dep,style,wc,stuff=True):
    box(f,a0,a1,0,dep,z-.12,z,col(wc)*.9,PLASTER)
    for x in np.arange(a0+.15,a1,.9): soup(f(np.array([[(x,0,z-.12),(x,dep*.8,z-.12),(x,0,z-.6)]])),np.zeros((1,3,2)),wc,PLASTER); box(f,x-.04,x+.04,0,dep*.7,z-.25,z-.12,wc,PLASTER)
    rc=pick(['#20242b','#1d5c4f','#5c2b1d','#b9bcc2']); rail(f,a0+.03,a1-.03,dep-.04,z,rc,style)
    for x,s in((a0+.03,1),(a1-.03,-1)): g=f.at(x,0,0,np.pi/2); rail(g,.0,dep-.05,0,z,rc,0)
    if stuff:
        if rng.random()<.75:
            tube(f,[(a0,dep+.05,z+1.75),(a1,dep+.05,z+1.75)],.005,'#ddd',FLAT,n=3); x=a0+.1
            while x<a1-.4: w=R(.35,.75); drape(f,x,min(x+w,a1),dep+.05,z+1.75,R(.6,1.3),pick(CLOTHC)); x+=w+R(.05,.4)
        for i in range(rng.integers(0,4)): plant(f.at(R(a0+.2,a1-.2),dep-.2,z))
        if rng.random()<.45: person(f.at(R(a0+.3,a1-.3),dep*.45,z,R(-.5,.5)),'stand',saree=rng.random()<.5)
def plant(f,s=1.):
    lathe(f,(0,0,0),[(0,0),(.09*s,0),(.13*s,.2*s)],'#a44a2a',PLASTER,n=8)
    for i in range(22): t=R(0,6.28);r=R(.05,.28)*s;z=.2*s+R(.05,.5)*s; p=np.array([math.cos(t)*r,math.sin(t)*r,z]); q=p+np.array([math.cos(t)*.09,math.sin(t)*.09,R(-.05,.08)]); w=np.array([-math.sin(t),math.cos(t),0])*.035; soup(f(np.array([[p-w,p+w,q]])),np.zeros((1,3,2)),pick(['#386641','#6a994e','#2d6a4f','#a7c957']),LEAF,1)
def ac(f,a,z): box(f,a,a+.8,.05,.36,z,z+.55,'#d8d5cb',PLASTER); tube(f,[(a+.3,.36,z+.28),(a+.3,.37,z+.28)],[.22,.2],'#3a3d42',METAL,n=14); box(f,a,a+.8,0,.36,z-.04,z,'#555',METAL)
def tank(f,s=1.): lathe(f,(0,0,0),[(.0,0),(.55*s,0),(.57*s,.1*s),(.55*s,.35*s),(.57*s,.4*s),(.55*s,.75*s),(.57*s,.8*s),(.53*s,1.15*s),(.25*s,1.38*s),(.24*s,1.48*s),(0,1.5*s)],pick(['#1c1e22','#24272c','#2b4d7a']),FLAT,n=14)
def cornice(f,w,z,c,dep=.22): box(f,-.02,w+.02,-.1,dep*.5,z-.16,z-.06,c,PLASTER); box(f,-.04,w+.04,-.1,dep,z-.06,z+.03,c,PLASTER)

SEQ=['conch','kite','store','puja','sweet','cloth','music','sound','gold','card','tailor','book','phone']
SIGN=dict(conch='conch1',kite='kite',store='store',puja='puja',sweet='sweet',cloth='cloth',music='music',sound='sound',gold='gold',card='card',tailor='tailor',book='book',phone='phone')
VS=dict(kite='v1',conch='v2',store='v3',sweet='v4',tailor='v5')
WALLC=dict(old=['#c9a66b','#b5544a','#d8b4a0','#a7b8a8','#c98f5a','#d9c7a3','#8fa9b5','#b96f63'],mid=['#d6cfc2','#9fc5b8','#e3b7a0','#bcd0dd','#e0cf8e','#c7a7c9','#cbb79b'],brick=['#a5533a','#9a4a34'])
def facade(f,w,fl,style,kind=None,h0=3.05,h=3.05,door=False,dark=False,power=1,batt=False,shut=False):
    c=col(pick(WALLC[style])); tr=np.clip(c*1.25+.08,0,1) if style=='old' else np.clip(c*.8,0,1); m=BRICK if style=='brick' else PLASTER; wc=pick(['#1f6f5c','#2b5d8a','#5b3a22','#6b8f71','#7a1f1f','#dcd7c9'])
    # ground floor
    ops=[]
    if kind: ops.append((.18,w-.18-(.95 if door else 0),.0,2.42))
    if door or not kind: ops.append((w-1.02,w-.15,.0,2.15,style=='old'))
    wall(f,0,w,0,h0,ops,c,m)
    if kind:
        a0,a1=ops[0][:2]; n=max(1,int(round((a1-a0)/3.4))); s=(a1-a0)/n
        for i in range(n):
            kd=kind if i==0 else pick(SEQ); x0,x1=a0+i*s+.03,a0+(i+1)*s-.03; shop(f,x0,x1,2.4,kd,pick([TUBE,TUBE,WARM*1.1]),shut=shut or (i>0 and rng.random()<.35),batt=batt and i==0)
            if i: box(f,x0-.12,x0+.02,-.2,.02,0,2.42,c,PLASTER)
            g=f.at((x0+x1)/2,.12,0); r=ATLAS[SIGN[kd]]; sw=min(x1-x0,3.0); sh=sw*r[3]/r[2]; 
            box(g,-sw/2-.03,sw/2+.03,-.1,-.01,2.5,2.56+sh,'#2b2118',METAL); tex(g,-sw/2,sw/2,2.53,2.53+sh,0,SIGN[kd])
            if rng.random()<.6: LAMPS.append([*g(np.array([0,.55,2.5+sh+.12])),*(WARM*.9),0]); tube(g,[(0,0,2.6+sh),(0,.5,2.72+sh)],.012,'#222',METAL,n=4); ball(g,(0,.52,2.68+sh),.05,[1,.92,.75],EMIT,n=6)
            if kd in VS and rng.random()<.9: q=f.at(x0+.1,.05,0,np.pi/2); r=ATLAS[VS[kd]]; box(q,.04,.56,-.03,.03,3.3,5.2,'#222',METAL); tex(q,.05,.55,3.34,5.16,.035,VS[kd]); tex(f.at(x0+.1,.05,0,-np.pi/2),-.55,-.05,3.34,5.16,.035,VS[kd])
            if rng.random()<.5: # tarp awning
                P=np.zeros((5,4,3));uv=np.zeros((5,4,2))
                for u in range(5):
                    for v in range(4): P[u,v]=(x0+(x1-x0)*u/4,.1+v*.38,2.5-v*.13-.05*math.sin(u*1.5+v)*(v>0))
                grid(f(P),uv,pick(['#1f6fb2','#e76f51','#2a9d8f','#f2cc4d']),CLOTH,1); [tube(f,[(x,.05,2.1),(x,1.22,2.1)],.012,'#7f5539',WOOD,n=4) for x in(x0+.05,x1-.05)]
    if door or not kind:
        a0,a1=w-1.02,w-.15; quad(f,[(a0,-.18,0),(a1,-.18,0),(a1,-.18,2.15),(a0,-.18,2.15)],wc,WOOD)
        for i in range(4): box(f,a0+.06+(i%2)*.43,a0+.4+(i%2)*.43,-.18,-.15,.2+(i//2)*.95,1.0+(i//2)*.95,col(wc)*.8,WOOD)
    if not kind:
        for i in range(int((w-1.4)/.45)): 
            p=pick(['p1','p2','p3','p4','p5']); x=.15+i*.45+R(-.05,.05); z=R(1.1,1.9); tex(f,x,x+.4,z,z+.56,.012+i*.001,p)
        if w>3: tex(f,.4,1.9,2.1,2.5,.02,'no')
    # upper floors
    nb=max(1,int(round(w/1.75))); bw=w/nb; bal=rng.integers(1,fl) if fl>1 else 0
    for k in range(1,fl):
        z=h0+(k-1)*h; hasb=(k==bal or (style!='old' and rng.random()<.45)); ops=[];W_=[]
        for i in range(nb):
            ww=min(.95,bw*.6); hh=2.15 if hasb else (1.75 if style=='old' else 1.25); zz=z+(.05 if hasb else (.55 if style=='old' else .95)); a=i*bw+(bw-ww)/2; ar=style=='old' and rng.random()<.8; ops.append((a,a+ww,zz,zz+hh,ar))
        wall(f,0,w,z,z+h,ops,c,m)
        for o in ops:
            window(f,o[0],o[2],o[1]-o[0],o[3]-o[2],style,wc,int(rng.random()<.5)*(1+int(rng.random()<.4)),o[4])
            if style=='old': 
                t=np.linspace(0,np.pi,9); cx=(o[0]+o[1])/2; rr=(o[1]-o[0])/2+.09; tube(f,[(cx+math.cos(q)*rr,.03,o[3]-(o[1]-o[0])/2+math.sin(q)*rr) for q in t],.05,tr,PLASTER,n=5); box(f,o[0]-.12,o[1]+.12,-.02,.12,o[2]-.1,o[2],tr,PLASTER)
            elif not hasb: box(f,o[0]-.15,o[1]+.15,-.02,.45,o[3]+.06,o[3]+.13,tr,PLASTER)
            if style!='old' and not hasb and rng.random()<.35: ac(f,o[0],o[2]-.75)
        if hasb: balcony(f,.1,w-.1,z+.02,R(.7,.95),int(style=='old'),tr)
        if style=='old':
            cornice(f,w,z+h,tr)
            for i in range(nb+1): x=min(max(i*bw,.1),w-.1); box(f,x-.1,x+.1,-.02,.07,z,z+h-.16,tr,PLASTER); box(f,x-.13,x+.13,-.02,.1,z+h-.38,z+h-.16,tr,PLASTER)
        elif style=='brick': box(f,0,w,-.05,.04,z-.12,z+.14,'#9c968c',ROOF)
    H=h0+(fl-1)*h; box(f,0,w,-.12,0,H,H+.75,c if style!='brick' else '#a5533a',m)
    if style=='old':
        cornice(f,w,H+.8,tr,.3)
        if w>3.4: quad(f,[(w*.3,.02,H+.8),(w*.7,.02,H+.8),(w*.58,.02,H+1.45),(w*.42,.02,H+1.45)],tr,PLASTER); ball(f,(w/2,.0,H+1.55),.14,tr,PLASTER)
        for x in np.arange(.2,w,1.2): lathe(f,(x,-.05,H+.8),[(.09,0),(.05,.1),(.11,.24),(0,.36)],tr,PLASTER,n=8)
    # pipes, meters, wires on the wall
    for x in(.06,w-.06):
        if rng.random()<.7: tube(f,[(x,.06,.1),(x+R(-.03,.03),.06,H*.5),(x,.06,H)],.045,pick(['#8d8a80','#6b3a2a','#b8b3a6']),METAL,n=6)
    for i in range(rng.integers(1,4)): z=R(2.9,4.2); P=[(x,.05+R(0,.05),z+R(-.09,.09)) for x in np.linspace(0,w,6)]; tube(f,P,.011,'#17181c',FLAT,n=4,caps=False)
    if rng.random()<.5: a=R(.3,max(.31,w-1)); box(f,a,a+.3,.0,.12,3.2,3.6,'#6b7078',METAL)
    if rng.random()<.4: a=R(.2,max(.21,w-1)); tex(f,a,a+.7,h0+.02,h0+.5,.13,'tolet')
    return H,c,m
