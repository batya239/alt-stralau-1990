# facades drawn from what the photos show (no copyrighted pixels used), with relief and glass. Run after facades.py. Usage: <root>
import cv2,numpy as np,json,sys
R=sys.argv[1];O=R+'/web/public/fac/';J=json.load(open(O+'fac.json'));rng=np.random.default_rng(7);SZ=json.load(open(R+'/web/public/ph/sizes.json'))
class T:
    def __init__(s,W,H,ppm=90):
        s.W,s.H,s.k=W,H,ppm;s.w,s.h=int(W*ppm),int(H*ppm);s.a=np.zeros((s.h,s.w,3),'f4');s.d=np.full((s.h,s.w),.0,'f4');s.g=np.zeros((s.h,s.w),'f4')
    def b(s,x0,y0,x1,y1):k=s.k;return slice(max(0,int(round(y0*k))),int(round(y1*k))),slice(max(0,int(round(x0*k))),int(round(x1*k)))  # metres from the top left
    def tex(s,id,tone,size=1,box=None,flat=0,keep=.5):  # tone = wanted average colour
        t=cv2.imread(f'{R}/web/public/ph/{id}/diff.jpg').astype('f4')/255;n=int(SZ[id]*size*s.k);t=cv2.resize(t,(n,n),interpolation=cv2.INTER_AREA);t=np.tile(t,(s.h//n+1,s.w//n+1,1))[:s.h,:s.w]
        if flat:t=t*(1-flat)+t.mean((0,1))*flat
        g=t.mean(2,keepdims=True);t=t/t.mean((0,1))*keep+g/g.mean()*(1-keep)
        q=s.b(*(box or(0,0,s.W,s.H)));s.a[q]=(t*np.array(tone[::-1],'f4'))[q]
    def rect(s,x0,y0,x1,y1,c,d=None):
        q=s.b(x0,y0,x1,y1);s.a[q]=np.array(c[::-1],'f4')*(1+rng.normal(0,.012,s.a[q].shape[:2]))[...,None];s.g[q]=0
        if d is not None:s.d[q]=d
    def shade(s,x0,y0,x1,y1,f):s.a[s.b(x0,y0,x1,y1)]*=f
    def glass(s,x0,y0,x1,y1,d=.14,curt=None,base=.045):
        q=s.b(x0,y0,x1,y1);h,w=s.a[q].shape[:2]
        if not h or not w:return
        g=np.linspace(1.3,.7,h)[:,None]*np.ones((1,w));c=np.dstack([g*base*1.1,g*base*1.05,g*base]);cu=rng.random() if curt is None else curt
        if cu<.62:  # net curtain or a half drawn blind
            v=.40+.035*np.sin(np.arange(w)*.22+rng.random()*6)+.012*np.sin(np.arange(w)*.61);m=np.zeros((h,w));m[:]=v if cu<.4 else 0
            if cu>=.4:m[:,:int(w*.3)]=v[:int(w*.3)];m[:,-int(w*.3):]=v[-int(w*.3):]
            c=c+m[...,None]*np.array([.86,.96,1])*.75
        s.a[q]=c;s.d[q]=d;s.g[q]=1
    def win(s,x0,y0,x1,y1,rec=.14,fr=(.74,.72,.66),cols=2,bar=.3,sill=(.42,.4,.36),curt=None,f=.06):
        s.glass(x0,y0,x1,y1,rec,curt)
        def L(a,b,c,d):s.rect(a,b,c,d,fr,rec-.05)
        L(x0,y0,x1,y0+f);L(x0,y1-f,x1,y1);L(x0,y0,x0+f,y1);L(x1-f,y0,x1,y1)
        for i in range(1,cols):x=x0+(x1-x0)*i/cols;L(x-f*.55,y0,x+f*.55,y1)
        if bar:y=y0+(y1-y0)*bar;L(x0,y-f*.5,x1,y+f*.5)
        if sill:s.rect(x0-.08,y1,x1+.08,y1+.07,sill,-.06)
    def grime(s,amt=.25,streak=.12):
        n=cv2.resize(rng.random((max(2,int(s.H*1.2)),max(2,int(s.W*1.2)))).astype('f4'),(s.w,s.h),interpolation=cv2.INTER_CUBIC);n2=cv2.resize(rng.random((max(2,int(s.H/2)),max(2,int(s.W*9)))).astype('f4'),(s.w,s.h),interpolation=cv2.INTER_LINEAR);wl=s.g<.5
        n=np.roll(n,0,1);f=1-amt*n-streak*n2;s.a=np.where(wl[...,None],s.a*f[...,None],s.a)
    def save(s,n):
        k=6;w=np.linspace(.5,0,k)[None,:]
        for m in(s.a,s.d):
            q=w[...,None] if m.ndim==3 else w;l=m[:,:k].copy();r=m[:,-k:][:,::-1].copy();m[:,:k]=l*(1-q)+r*q;m[:,-k:]=(r*(1-q)+l*q)[:,::-1]
        dep=s.d+.06;lum=cv2.cvtColor(np.clip(s.a,0,1),cv2.COLOR_BGR2GRAY);det=(lum-cv2.GaussianBlur(lum,(0,0),5))*.02*(s.g<.5);z=-cv2.GaussianBlur(dep,(0,0),.8)+det;gx=np.clip(cv2.Sobel(z,cv2.CV_32F,1,0)/8*s.k,-1,1);gy=np.clip(cv2.Sobel(z,cv2.CV_32F,0,1)/8*s.k,-1,1);G=s.g>.5;gx[G]=0;gy[G]=0
        N=np.dstack([np.ones_like(gx),gy,-gx]);N/=np.linalg.norm(N,axis=2,keepdims=True);ro=np.where(G,.1,.92).astype('f4')
        wr=lambda f,m,*q:cv2.imwrite(O+n+f,np.clip(m,0,255).astype('u1'),*q);J90=[cv2.IMWRITE_JPEG_QUALITY,92];wr('_c.jpg',s.a*255,J90);wr('_n.jpg',N*127.5+127.5,J90)
        wr('_h.png',np.dstack([np.zeros_like(ro),ro,np.clip(dep/.5,0,1)])*255) # red = depth / 0.5 m, green = roughness
        J[n]=dict(w=round(s.W,2),h=round(s.H,2),glass=round(float(G.mean()),3),px=[s.w,s.h])
BR=(.56,.37,.27)
def brick(t,m=BR,box=None):
    t.tex('red_bricks_04',m,1,box,.2,.8)
# --- glassworks main block: two rows of big grey glazed fields between brick posts, brick bands (scrapbook p. 95)
t=T(9,4.3);brick(t)
for i in range(3):
    x=i*3+.3;t.rect(x-.05,.55,x+2.45,3.75,(.36,.35,.32),.03);t.glass(x,.6,x+2.4,3.7,.12,1,.2)
    for j in range(8):t.shade(x+j*.3,.6,x+(j+.96)*.3,3.7,.86+.3*rng.random())
    for j in(1,2,3):t.rect(x+j*.6-.02,.6,x+j*.6+.02,3.7,(.3,.31,.3),.09)
    t.rect(x,2.1,x+2.4,2.16,(.3,.31,.3),.09)
    if rng.random()<.6:t.rect(x+.6,.62,x+1.2,1.3,(.05,.055,.06),.2)
t.grime(.2);t.save('gw_band')
t=T(9,4.4);brick(t,(.40,.28,.22));t.rect(0,.2,9,4.4,(.07,.065,.06),.25)
for i in range(3):
    t.rect(i*3-.2,.2,i*3+.2,4.4,(.42,.4,.36),0);t.rect(i*3+.5,1.0,i*3+2.4,4.3,[(.17,.2,.19),(.22,.13,.09),(.16,.17,.18)][i],.16)
    for j in range(5):t.rect(i*3+.5+j*.47,1.0,i*3+.52+j*.47,4.3,(.09,.09,.09),.18)
t.rect(0,0,9,.35,(.45,.42,.38),-.04);t.grime(.3);t.save('gw_gnd')
t=T(24,13);brick(t);t.rect(11.0,1.0,13.8,6.6,(.62,.61,.56),.08);t.rect(11.0,7.2,13.8,9.6,(.6,.59,.54),.08)   # end wall: brick with one tall glazed strip
for j in range(9):t.rect(11+j*.31,1,11.03+j*.31,9.6,(.42,.41,.38),.1)
t.rect(13.8,1.0,14.7,9.6,(.09,.1,.1),.14);t.rect(11,6.6,14.7,7.2,(.5,.3,.2),0);t.rect(14.9,0,15.05,13,(.3,.2,.14),.02);t.rect(1.5,9.8,10.6,13,(.06,.055,.05),.3);t.rect(11,10,14.7,13,(.13,.17,.15),.12);t.rect(0,0,24,.25,(.2,.19,.18),-.05);t.grime(.22);t.save('gw_end')
# --- Goldenes Haus: curtain wall, bronze-coloured panels with fine mullions, white window strips (p. 52-53)
t=T(9.6,3.6);t.rect(0,0,9.6,3.6,(.33,.235,.125),.02)
for i in range(12):
    x=i*.8;t.shade(x,1.95,x+.8,3.6,.9+.2*rng.random());o=rng.random();t.glass(x+.06,.3,x+.74,1.85,.07,.2 if o<.55 else 1,.06);t.rect(x-.035,0,x+.035,3.6,(.42,.36,.26),-.03)
    for y in(.27,1.85):t.rect(x,y-.03,x+.8,y+.04,(.5,.47,.4),0)
t.grime(.12,.1);t.save('gold')
t=T(6,3.6);t.tex('concrete_wall_007',(.62,.61,.58),1.4);t.rect(0,0,6,.03,(.35,.34,.32),.02);t.rect(0,0,.03,3.6,(.35,.34,.32),.02);t.rect(3,0,3.03,3.6,(.35,.34,.32),.02);t.grime(.15,.15);t.save('shaft')
# --- Haus der Binnenschiffahrt: no photo of the walls found; plain East German office slab, invented
t=T(7.2,3.3);t.tex('concrete_wall_007',(.52,.52,.50),1.2)
for i in range(3):
    x=i*2.4;t.win(x+.18,.75,x+2.22,2.35,.12,(.7,.69,.64),3,0,curt=rng.random());t.rect(x,0,x+.03,3.3,(.3,.3,.28),.015)
t.rect(0,0,7.2,.04,(.3,.3,.28),.015);t.grime(.22,.2);t.save('slab')
# --- waterways institute: cream render, white cross-bar windows, rough grey base storey (Commons 2012)
t=T(9.3,3.55);t.tex('plastered_wall_04',(.74,.69,.56),1.2)
for i in range(3):
    x=i*3.1+.95;t.rect(x-.12,.62,x+1.32,2.82,(.62,.58,.48),-.02);t.win(x,.75,x+1.2,2.65,.16,cols=2,bar=.33,curt=rng.random());t.rect(x,1.95,x+1.2,2.0,(.74,.72,.66),.1)
t.rect(0,3.35,9.3,3.5,(.5,.47,.4),-.05);t.grime(.12,.14);t.save('fas_up')
t=T(9.3,3.4);t.tex('worn_mossy_plasterwall',(.50,.49,.46),1.6,flat=.45)
for i in range(3):x=i*3.1+.95;t.win(x,.7,x+1.2,2.1,.2,cols=2,bar=0,curt=.9)
for y in(.0,.55,1.1,1.65,2.2,2.75):t.rect(0,y,9.3,y+.025,(.28,.27,.25),.03) if y in(0,2.75) else None
t.grime(.35,.25);t.save('fas_gnd')
# --- villa: dark grey render, white casements, wide triple window over the door (January 1974)
DG=(.55,.50,.44)
t=T(20,9.2);t.tex('grey_plaster_02',DG,2.2,flat=.6);WX=[(1.9,1.35,2),(5.3,.95,1),(8.55,2.3,3),(13.4,.95,1),(16.7,1.35,2)]
for i,(x,w,c) in enumerate(WX):
    t.win(x,1.75,x+w,3.75,.16,cols=c,bar=.0 if c==1 else .28,curt=.2)
    if i!=2:t.win(x,5.05,x+w,7.05,.16,cols=c,bar=.28,curt=.2);t.win(x+.1,8.0,x+w-.1,8.85,.16,cols=c,bar=0,curt=.9)
t.rect(8.9,6.2,10.5,6.55,(.6,.58,.52),-.03);t.win(9.0,6.0,10.4,6.5,.16,cols=2,bar=0,curt=.9);t.rect(9.0,6.55,10.4,8.75,(.17,.12,.08),.2);t.rect(9.68,6.55,9.72,8.75,(.06,.05,.04),.2)
t.rect(0,0,20,.35,(.5,.47,.41),-.16);t.rect(0,.35,20,.55,(.42,.4,.35),-.08);t.rect(0,7.45,20,7.6,(.4,.38,.34),-.05);t.shade(0,7.6,20,9.2,.8);t.grime(.16,.14);t.save('villa')
t=T(6.5,9.2);t.tex('grey_plaster_02',DG,2.2,flat=.6);t.win(2.55,1.75,3.9,3.75,.16,curt=.2);t.win(2.55,5.05,3.9,7.05,.16,curt=.5);t.win(2.7,8.0,3.8,8.85,.16,bar=0,curt=.9);t.rect(0,0,6.5,.35,(.5,.47,.41),-.16);t.rect(0,.35,6.5,.55,(.42,.4,.35),-.08);t.rect(0,7.45,6.5,7.6,(.4,.38,.34),-.05);t.shade(0,7.6,6.5,9.2,.8);t.grime(.16,.14);t.save('villa_side')
# --- Alt-Stralau 46: dark brick, narrow close-set white windows (Bundesarchiv 183-P0323-0002, 1975; scrapbook p. 61)
t=T(7.2,3.5);brick(t,(.40,.29,.23))
for i in range(3):x=i*2.4+.7;t.rect(x-.08,.62,x+1.08,.8,(.44,.27,.2),-.01);t.win(x,.8,x+1.0,2.5,.16,curt=rng.random())
t.grime(.2,.15);t.save('b46')
# --- Weidner: dark brick, three rendered fields, painted name board (p. 53)
DB=(.42,.28,.21);t=T(9.3,7.6);t.tex('red_bricks_04',DB,1);t.rect(0,.0,9.3,.18,(.16,.12,.1),-.05)
for i in range(3):
    x=1.25+i*2.45;q=(x,2.75,x+1.95,6.6);t.tex('plastered_wall_04',(.66,.59,.46),1,q);t.d[t.b(*q)]=.1;t.rect(x+.8,3.0,x+1.15,3.35,(.16,.13,.11),.0)
t.win(1.75,4.75,2.8,6.45,.2,curt=.5);[t.win(x,4.85,x+.55,6.2,.2,cols=1,curt=.1) for x in(4.05,4.95)];q=(6.2,5.4,8.0,6.6);t.tex('red_bricks_04',(.44,.29,.22),1,q)
q=(1.1,1.15,8.3,2.3);t.tex('plastered_wall_04',(.56,.50,.40),1,q);t.d[t.b(*q)]=.04;a=np.clip(t.a[t.b(*q)]*255,0,255).astype('u1').copy()
from PIL import Image,ImageDraw,ImageFont
im=Image.fromarray(a[:,:,::-1]);dr=ImageDraw.Draw(im)
def fnt(s):
    for p in('/System/Library/Fonts/Supplemental/Bodoni 72.ttc','/System/Library/Fonts/Supplemental/Georgia Bold.ttf','/System/Library/Fonts/Supplemental/Times New Roman Bold.ttf'):
        try:return ImageFont.truetype(p,s)
        except OSError:pass
for s,y,z in(('Gustav Weidner',.32,62),('Mörtelwerke',.8,34)):dr.text((im.width/2,im.height*y),s,fill=(34,24,20),font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Georgia Bold.ttf',z),anchor='mm')
t.a[t.b(*q)]=np.array(im)[:,:,::-1].astype('f4')/255;t.grime(.3,.25);t.save('weidner')
# --- ground floors of Alt-Stralau 10, 11, 12 (p. 53, 81, 82): grey rusticated render, brown brick plinth, gateway
def gate(t,x,y0,c):
    t.rect(x-.25,y0-.3,x+2.75,4.2,(.33,.31,.28),-.03);t.rect(x,y0,x+2.5,4.2,(.2,.2,.19),.25);[t.glass(x+.08+i*.6,y0+.08,x+.62+i*.6,y0+.95,.27,1,.13) for i in range(4)]
    for i in(0,1):t.rect(x+.04+i*1.24,y0+1.1,x+1.22+i*1.24,4.15,c,.2);t.glass(x+.14+i*1.24,y0+1.2,x+.6+i*1.24,y0+2.1,.23,1,.12);t.glass(x+.66+i*1.24,y0+1.2,x+1.12+i*1.24,y0+2.1,.23,1,.12)
def ground(n,wall,col,wins,door,g,dc,wf):
    t=T(13,4.2);t.tex('worn_mossy_plasterwall',wall,1.8,flat=.5)
    for y in np.arange(.5,3.2,.45):t.rect(0,y,13,y+.02,(.2,.19,.18),.02)
    t.tex('red_bricks_04',(.36,.26,.22),1,(0,3.4,13,4.2));t.rect(0,0,13,.16,(.38,.36,.32),-.12)
    if col:q=(3.6,.5,12.6,3.4);t.tex('plastered_wall_04',col,1,q)
    for x in wins:t.win(x,1.0,x+1.25,3.0,.2,wf,2,.3,curt=.3)
    t.rect(door,.8,door+1.1,3.6,dc,.28);t.rect(door-.12,.7,door,3.6,(.34,.42,.46),.0);gate(t,g,.75,(.55,.6,.6));t.grime(.2,.2);t.save(n)
W0=(.62,.56,.48);WF=(.62,.58,.48)
ground('gr12',W0,None,(6.6,8.6,10.6),4.6,.6,(.42,.28,.08),(.33,.42,.47));ground('gr11',W0,(.50,.56,.60),(4.3,8.2,10.5),6.6,.6,(.07,.07,.06),WF);ground('gr10',W0,None,(4.2,6.2,8.2,10.6),0.0+11.75,.6,(.2,.13,.09),WF)
# --- kindergarten Bahrfeldtstrasse 9-10: grey-brown rough-cast, red-brown window frames (architect's pictures from before 2015, scrapbook p. 94)
KW=(.47,.415,.355);RB=(.36,.17,.13);CW=(.80,.79,.74);KH=7.85;PX=31.6/13
def kwall(w):
    t=T(w,KH,80);t.tex('grey_plaster_02',KW,1.1,flat=.35);n=rng.random((t.h//3+1,t.w//3+1)).astype('f4');n=cv2.resize(n,(t.w,t.h),interpolation=cv2.INTER_LINEAR);t.a*=(.86+.28*n)[...,None];t.d+=(.5-n)*.012;t.rect(0,7.15,w,KH,(.30,.28,.26),-.03);return t
def kw(t,c,top,w,h,surr,**q):
    x=c-w/2
    if surr:t.rect(x-surr,top-surr,x+w+surr,top+h+.05,RB,-.05);t.rect(x-surr-.06,top+h,x+w+surr+.06,top+h+.13,RB,-.12);[t.rect(x+o,top+h+.13,x+o+.14,top+h+.27,RB,-.08) for o in(0,w-.14)]
    t.win(x,top,x+w,top+h,.14,CW,2,sill=None if surr>.1 else RB,**q)
t=kwall(31.6)
for i in range(13):
    c=(i+.5)*PX
    if i==6:
        t.rect(c-1.1,.35,c+1.1,7.2,(.38,.33,.285),-.08);t.rect(c-.75,1.1,c+.75,5.9,RB,-.12);t.rect(c-.95,5.9,c+.95,6.05,RB,-.2);[t.rect(c+o,6.05,c+o+.18,6.25,RB,-.14) for o in(-.75,.57)]
        for j in range(5):
            for o in(-.6,.03):y=1.25+j*.92;t.glass(c+o,y,c+o+.57,y+.88,.1,1,.06);[t.rect(*r,(.78,.73,.52),.03) for r in((c+o,y,c+o+.05,y+.88),(c+o+.52,y,c+o+.57,y+.88),(c+o,y,c+o+.57,y+.05),(c+o,y+.83,c+o+.57,y+.88))]
        continue
    kw(t,c,1.05,1.1,1.45,.06,bar=.5);kw(t,c,4.25,1.25,1.95,.17,bar=.3)
t.grime(.2,.16);t.save('kita_st')
t=kwall(31.6);P14=31.6/14
for i in range(14):
    c=(i+.5)*P14;kw(t,c,1.05,1.05,1.45,.06,bar=.5)
    if i==1:t.rect(c-.62,4.35,c+.62,7.55,RB,-.05);t.rect(c-.5,4.5,c+.5,7.55,(.24,.17,.11),.18);t.glass(c-.38,4.6,c+.38,5.5,.15,1,.08)
    elif i in(6,7):pass
    elif i in(11,12):t.rect(c-.55,4.7,c+.55,7.5,(.16,.12,.09),.18)
    else:kw(t,c,4.25,1.2,1.95,.17,bar=.3)
c=7*P14;t.rect(c-1.7,4.5,c+1.7,7.6,(.08,.075,.07),.3)
for o in(-1.6,-.55,.5):t.glass(c+o,4.65,c+o+1.05,7.4,.24,1,.1);t.rect(c+o,4.65,c+o+.07,7.5,(.45,.4,.32),.2)
t.grime(.2,.16);t.save('kita_gd')
t=kwall(12.3)
for c in(3.2,9.1):kw(t,c,1.05,1.05,1.45,.06,bar=.5);kw(t,c,4.25,1.2,1.95,.17,bar=.3)
t.grime(.2,.18);t.save('kita_end')
# --- Bahrfeldtstrasse 36: light grey concrete panels, blue window bands (photo of 2011, CC BY-SA 3.0, Assenmacher; whether the blue is original is not known)
t=T(7.2,3.6);t.tex('concrete_wall_007',(.60,.59,.56),1.3);BL=(.13,.33,.56);t.rect(0,.75,7.2,2.6,BL,.05)
for i in range(6):x=i*1.2;t.win(x+.05,.8,x+1.15,2.55,.12,BL,1,.32,sill=None,curt=rng.random(),f=.07)
for x in(0,3.6):t.rect(x,0,x+.03,3.6,(.33,.32,.3),.02)
t.rect(0,0,7.2,.03,(.33,.32,.3),.02);t.rect(0,2.6,7.2,2.66,(.4,.4,.38),-.05);t.grime(.13,.12);t.save('wtz')
# --- Alt-Stralau 34 in its last years as a closed children's home: iron bars drawn over the photo facade (former inmates' memories; pattern assumed)
a={k:cv2.imread(O+'sc_full'+k) for k in('_c.jpg','_n.jpg','_h.png')}
for x0,y0,x1,y1 in((83,208,207,370),(332,208,455,372),(88,540,222,724),(355,543,486,725),(93,942,236,1137),(377,947,516,1140)):
    P=[(x,y0-4,x+3,y1+3) for x in np.linspace(x0+3,x1-5,10).astype(int)]+[(x0-4,y,x1+4,y+4) for y in np.linspace(y0+6,y1-10,4).astype(int)]
    for l,t0,r0,b0 in P:
        a['_c.jpg'][t0+4:b0+4,l+4:r0+4]=(a['_c.jpg'][t0+4:b0+4,l+4:r0+4]*.6).astype('u1');
    for l,t0,r0,b0 in P:
        a['_c.jpg'][t0:b0,l:r0]=(30,32,34);a['_n.jpg'][t0:b0,l:r0]=(255,128,128);a['_h.png'][t0:b0,l:r0,1]=170
for k,v in a.items():cv2.imwrite(O+'sc_bar'+k,v,*([[1,92]] if 'jpg' in k else []))
J['sc_bar']=dict(J['sc_full'])
json.dump(J,open(O+'fac.json','w'));N='sc_bar kita_st kita_gd kita_end wtz gw_band gw_gnd gw_end gold shaft slab fas_up fas_gnd villa villa_side weidner b46 gr12 gr11 gr10'.split()
S=[]
for n in N:a=cv2.imread(O+n+'_c.jpg');k=min(460/a.shape[1],300/a.shape[0]);b=np.full((320,480,3),40,'u1');a=cv2.resize(a,None,fx=k,fy=k,interpolation=3);b[:a.shape[0],:a.shape[1]]=a;cv2.putText(b,n,(5,315),0,.5,(255,255,255),1);S.append(b)
while len(S)%4:S.append(S[0]*0)
cv2.imwrite(R+'/data/work/s2/fac.jpg',np.vstack([np.hstack(S[i:i+4]) for i in range(0,len(S),4)]))
