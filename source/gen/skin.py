import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Nightjar's skin: tape, seams, rivets, radiators, stencils. Two images: a = (brightness, roughness, metal), n = (normal x, normal y, cut-out)
# u covers azimuth -100..100 degrees (mirrored past that), v covers y = -7.4 .. 2.8
import sys,math; sys.path.insert(0,ROOT+'/models')
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from ship import HATCH,HB,WIN,scale,con,TA,SL,R
W,H=2048,2048; Y0,Y1=-7.4,2.8; A0=math.radians(100); rng=np.random.default_rng(3)
def px(a,y): return ((-a/A0)*.5+.5)*W,(Y1-y)/(Y1-Y0)*H
MX=W/(2*A0*R); MY=H/(Y1-Y0) # pixels per metre on the cylinder
def noise(w,h,s,seed): r=np.random.default_rng(seed); return cv2.resize(r.random((max(2,int(h/s)+2),max(2,int(w/s)+2))).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC)
def fbm(s,seed,o=4): return sum(noise(W,H,s/2**k,seed+k)*.5**k for k in range(o))/sum(.5**k for k in range(o))
yy=Y1-(np.arange(H)+.5)/H*(Y1-Y0); aa=-((np.arange(W)+.5)/W-.5)*2*A0; Yg,Ag=np.meshgrid(yy,aa,indexing='ij')
lum=np.full((H,W),.62,np.float32); rough=np.full((H,W),.45,np.float32); metal=np.zeros((H,W),np.float32); hgt=np.zeros((H,W),np.float32) # metres
sm=Yg<.0; cm=~sm
# service module: painted aluminium sheet with a faint oil-can waviness
lum[sm]=.42; rough[sm]=.48; metal[sm]=.66; hgt+=np.where(sm,(fbm(190,5,3)-.5)*.0045,0)
lum+=np.where(sm,(fbm(300,8,3)-.5)*.10,0)
for a0,a1 in ((-100,-86),(-86,-34),(-34,34),(34,86),(86,100)): # every sheet came off a different roll
    for y0,y1 in ((-7.4,-6.62),(-6.62,-3.62),(-3.62,-1.62),(-1.62,-.6),(-.6,0)): m=(Ag>math.radians(a0))&(Ag<=math.radians(a1))&(Yg>y0)&(Yg<=y1); lum[m]*=1+rng.uniform(-.10,.07); rough[m]+=rng.uniform(-.06,.06)
def line(a0,y0,a1,y1,w,d,dl=0.): # groove: width in metres
    p,q=px(a0,y0),px(a1,y1); m=np.zeros((H,W),np.uint8); cv2.line(m,tuple(int(round(v*16)) for v in p),tuple(int(round(v*16)) for v in q),255,max(1,int(round(w*(MX if abs(a1-a0)<1e-6 else MY)))),cv2.LINE_AA,4); k=m.astype(np.float32)/255; hgt[:]-=k*d; lum[:]*=1-k*dl
def rivets(P,r=.0045,h=.0011):
    for a,y in P:
        x,v=px(a,y); rx,ry=r*MX,r*MY; m=int(max(rx,ry)*2+2); i,j=int(x),int(v)
        if i-m<0 or j-m<0 or i+m>=W or j+m>=H: continue
        jj,ii=np.mgrid[j-m:j+m+1,i-m:i+m+1]; d=((ii+.5-x)/rx)**2+((jj+.5-v)/ry)**2; hgt[j-m:j+m+1,i-m:i+m+1]+=np.clip(1-d,0,1)*h; lum[j-m:j+m+1,i-m:i+m+1]*=1-.25*np.clip(1.6-abs(d-1)*2,0,1)*.6
for d in (-86,-34,34,86): # sector seams
    a=math.radians(d); line(a,-7.35,a,-.02,.008,.0025,.55); rivets([(a+s*.030/R,y) for s in (-1,1) for y in np.arange(-7.3,-.02,.052)])
for y in (-.60,-1.62,-3.62,-6.62,-7.28): line(-A0,y,A0,y,.008,.0022,.5); rivets([(a,y+s*.030) for s in (-1,1) for a in np.arange(-A0,A0,.055/R)])
for d in (-60,-12,12,60): a=math.radians(d); line(a,-3.6,a,-1.64,.005,.0015,.35); rivets([(a+s*.022/R,y) for s in (-1,1) for y in np.arange(-3.55,-1.66,.09)],.0038,.0008)
def door(a,y,w,h,r=.03): # access panel with screws
    P=np.array([px(a+x/R,y+z) for x,z in [(-w/2+r+r*math.cos(t),-h/2+r+r*math.sin(t)) for t in np.linspace(math.pi,1.5*math.pi,6)]+[(w/2-r+r*math.cos(t),-h/2+r+r*math.sin(t)) for t in np.linspace(1.5*math.pi,2*math.pi,6)]+[(w/2-r+r*math.cos(t),h/2-r+r*math.sin(t)) for t in np.linspace(0,.5*math.pi,6)]+[(-w/2+r+r*math.cos(t),h/2-r+r*math.sin(t)) for t in np.linspace(.5*math.pi,math.pi,6)]])
    m=np.zeros((H,W),np.uint8); cv2.polylines(m,[np.round(P*16).astype(np.int32)],True,255,2,cv2.LINE_AA,4); k=m/255.; hgt[:]-=k*.002; lum[:]*=1-k*.5; f=np.zeros((H,W),np.uint8); cv2.fillPoly(f,[np.round(P*16).astype(np.int32)],255,cv2.LINE_AA,4); lum[:]*=1+(f/255.)*rng.uniform(-.07,.07); n=lambda L:max(2,int(L/.11)); rivets([(a+x/R,y+s*(h/2-.022)) for s in (-1,1) for x in np.linspace(-w/2+.03,w/2-.03,n(w))]+[(a+s*(w/2-.022)/R,y+z) for s in (-1,1) for z in np.linspace(-h/2+.03,h/2-.03,n(h))],.0042,-.0009)
for a,y,w,h in ((-.40,-2.0,.36,.30),(.42,-1.95,.30,.42),(-.44,-4.6,.42,.55),(.45,-5.4,.34,.34),(-.30,-6.1,.24,.24),(.36,-3.0,.26,.20),(-.75,-1.3,.5,.4),(.95,-2.6,.5,.7),(-1.0,-2.6,.6,.5)): door(a,y,w,h)
# radiators: white paint, coolant tubes just showing
def rad(a0,a1,y0,y1,step,horiz):
    m=(Ag>a0)&(Ag<a1)&(Yg>y0)&(Yg<y1); lum[m]=.80; rough[m]=.62; metal[m]=0; t=(Yg-y0)/step if horiz else (Ag-a0)*R/step; hgt[m]+=(np.exp(-((t-np.floor(t)-.5)/.13)**2)*.0012)[m]; lum[m]*=(1-.10*np.exp(-((t-np.floor(t)-.5)/.10)**2))[m]
for k in range(-4,5): a=k*np.pi/4+np.pi/8; rad(a-.34,a+.34,-.52,-.08,.075,True)
for a in (math.radians(58),math.radians(-62)): rad(a-.52,a+.52,-6.55,-3.7,.19,True); rivets([(a+s*.505,y) for s in (-1,1) for y in np.arange(-6.5,-3.72,.12)]+[(a+x,y) for y in (-6.52,-3.73) for x in np.linspace(-.49,.49,17)],.006,.0008)
# command module: overlapping bands of silver tape, each its own shade, wrinkled where the cone closes
y=.36; k=0
while y<2.56:
    w=rng.uniform(.085,.105); m=(Yg>=y)&(Yg<y+w); cut=np.sort(rng.uniform(-A0,A0,rng.integers(2,5))); seg=np.searchsorted(cut,aa); sh=rng.uniform(-.10,.10,8)[seg]; rs=rng.uniform(-.07,.09,8)[seg]; lum[m]=(.80+sh+rng.uniform(-.05,.05))[None,:].repeat(H,0)[m]; rough[m]=(.23+rs)[None,:].repeat(H,0)[m]; metal[m]=1; e=np.clip((Yg-y)/.012,0,1); hgt[m]+=(e*.0009+k%2*.0002)[m]; lum[m]*=(.72+.28*np.clip((Yg-y)/.006,0,1))[m]
    for c in cut: line(c,y,c,y+w,.003,.0010,.4)
    y+=w-.004; k+=1
wr=np.abs(fbm(60,31,4)-.5)*2; wr2=np.abs(cv2.resize(noise(W*2,H//2,46,41),(W,H))-.5)*2; hgt+=np.where(cm,(1-np.clip(wr*3.2,0,1))**2*.0016+(1-np.clip(wr2*3.6,0,1))**2*.0013+(fbm(26,51,3)-.5)*.0012,0); rough+=np.where(cm,(fbm(80,61,3)-.5)*.14,0)
# soot and heat round the thrusters, streaks, handling marks
for d in (27,-63): 
    a=math.radians(d); r2=((Ag-a)*R/.55)**2+((Yg+1.02)/.80)**2; s=np.exp(-r2*1.6)*(.55+.45*fbm(40,71,3)); lum*=1-.55*s; rough+=.25*s; metal*=1-.5*s
gr=fbm(14,81,3)*fbm(160,85,2); lum*=1-.07*np.clip(gr*2.6-.55,0,1); rough+=.08*np.clip(gr*2.6-.55,0,1); st=cv2.resize(rng.random((24,W//3)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); lum*=1-.07*np.clip(st*2-1.1,0,1)*sm
# stencils
def text(s,a,y,size,rot=0,val=.05,font='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',sp=0):
    f=ImageFont.truetype(font,int(size*MY)); im=Image.new('L',(4096,1024),0); d=ImageDraw.Draw(im); x=40
    for c in s: d.text((x,300),c,font=f,fill=255); x+=d.textlength(c,font=f)+sp*size*MY
    b=im.getbbox(); im=im.crop(b); im=im.resize((max(1,int(im.width*(MX/MY if rot==0 else 1))),max(1,int(im.height*(1 if rot==0 else MX/MY)))),Image.LANCZOS)
    if rot: im=im.rotate(rot,expand=True,resample=Image.BICUBIC)
    p=np.asarray(im,np.float32)/255; X,Y=px(a,y); i,j=int(X-p.shape[1]/2),int(Y-p.shape[0]/2); i0,j0=max(0,i),max(0,j); q=p[j0-j:,i0-i:]; q=q[:H-j0,:W-i0]; q=q*(1-.35*(noise(q.shape[1],q.shape[0],6,int(abs(a*97+y*31))+3)>.80)); s_=(slice(j0,j0+q.shape[0]),slice(i0,i0+q.shape[1])); lum[s_]=lum[s_]*(1-q)+val*q; rough[s_]=rough[s_]*(1-q)+.6*q; metal[s_]*=1-q
text('UNITED STATES',.60,-2.62,.30,-90,sp=.25); text('UNITED STATES',-.60,-2.62,.30,-90,sp=.25); text('NIGHTJAR',0,-4.62,.17,-90,sp=.12)
for s,a,y,z in (('RESCUE',.0,.56,.040),('HAND HOLD',-.28,-2.36,.032),('HAND HOLD',.28,-3.86,.032),('NO STEP',.30,-.70,.036),('CAUTION  THRUSTER',-.02,-1.72,.034),('KEEP CLEAR',.03,-1.72,.034),('PULL TO OPEN',0,.70,.030),('EVA LIGHT',-.42,-.66,.026),('PURGE',.42,-1.72,.026),('GN2 FILL',-.40,-2.20,.026),('HE VENT',.45,-5.60,.026),('SECTOR 1',.20,-1.75,.030),('SECTOR 6',-.22,-1.75,.030),('SECTOR 1',.20,-6.5,.030),('CSM-121',-.24,-7.05,.06)): text(s,a,y,z,-90)
for a in (-.115,.115): # hazard stripes where the bad thruster fires across the rail
    m=(np.abs(Ag-a)<.10)&(Yg>-1.40)&(Yg<-.66); s=((Ag*R*1.0+Yg)*9%1)<.5; k=m&s; lum[k]=lum[k]*.5+.03; 
# cut-outs: hatch and windows. third channel of the normal map, 1 = metal, 0 = hole; smooth edge
cut=np.full((H*2,W*2),255,np.uint8)
def hole(c,b0,o):
    P=[]
    for x,y in o: q=con(c,b0+y,x); P.append((math.atan2(q[2],q[0]),q[1]))
    P=np.array([px(a,y) for a,y in P])*2; cv2.fillPoly(cut,[np.round(P*16).astype(np.int32)],0,cv2.LINE_AA,4)
hole(0,HB,scale(HATCH,1,-.022))
for c,b,o in WIN: hole(c,b,scale(o,1,-.030))
cut=cv2.GaussianBlur(cv2.resize(cut,(W,H),interpolation=cv2.INTER_AREA),(0,0),1.0)
gx=(np.roll(hgt,-1,1)-np.roll(hgt,1,1))*.5*MX; gy=(np.roll(hgt,-1,0)-np.roll(hgt,1,0))*.5*MY # slope toward +azimuth and toward -y
enc=lambda g:np.clip(127.5+127.5*g/(np.abs(g)+.35),0,255).astype(np.uint8)
a=np.stack([np.clip(np.sqrt(np.clip(lum,0,1))*255,0,255),np.clip(rough,.05,1)*255,np.clip(metal,0,1)*255],2).astype(np.uint8); n=np.stack([enc(gx),enc(gy),cut],2)
O=ROOT+'/public/data/'; Image.fromarray(a).save(O+'skin_a.webp',quality=82,method=5); Image.fromarray(n).save(O+'skin_n.webp',quality=86,method=5)
import os; print(os.path.getsize(O+'skin_a.webp')//1024,os.path.getsize(O+'skin_n.webp')//1024,'KB'); Image.fromarray(np.hstack([cv2.resize(a,(900,900),interpolation=cv2.INTER_AREA),cv2.resize(n,(900,900),interpolation=cv2.INTER_AREA)])).save('/tmp/tn/skin.jpg',quality=88)
