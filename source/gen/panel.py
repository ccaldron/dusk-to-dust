import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Instrument panel artwork: faces and legends. Needles, drums and switches are real geometry in the game.
import math, sys; sys.path.insert(0,ROOT+'/models')
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
S=2; W,H=1024*S,1024*S; im=Image.new('RGB',(W,H),(54,57,60)); d=ImageDraw.Draw(im)
fp='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
F=lambda s:ImageFont.truetype(fp,int(s*S))
AX=.44/.35 # panel is wider than tall, texture is square
def X(u):return u*W
def Y(v):return (1-v)*H
def text(u,v,t,s,fill=(226,226,216),anchor='mm'):
    f=F(s); b=f.getbbox(t); w,h=b[2]-b[0]+8,b[3]-b[1]+8; q=Image.new('L',(w,h),0); ImageDraw.Draw(q).text((4-b[0],4-b[1]),t,font=f,fill=255); q=q.resize((max(1,int(w/AX)),h),Image.LANCZOS); x=X(u)-(q.width/2 if anchor[0]=='m' else 0 if anchor[0]=='l' else q.width); y=Y(v)-q.height/2; im.paste(Image.new('RGB',q.size,fill),(int(x),int(y)),q)
def ell(u,v,r,fill=None,outline=None,width=1): rx,ry=r/.44*W,r/.35*H; d.ellipse([X(u)-rx,Y(v)-ry,X(u)+rx,Y(v)+ry],fill=fill,outline=outline,width=width)
def pol(u,v,r,a): return (X(u)+math.sin(math.radians(a))*r/.44*W,Y(v)-math.cos(math.radians(a))*r/.35*H)
def tick(u,v,r0,r1,a,w=3,fill=(232,232,222)): d.line([pol(u,v,r0,a),pol(u,v,r1,a)],fill=fill,width=int(w*S))
def dial(u,v,r,lo,hi,maj,mnr,a0=-135,a1=135,fs=22,fmt=str,arcs=(),title=None,ts=15):
    ell(u,v,r*1.03,fill=(16,17,18))
    for c,b,e in arcs:
        n=40
        for i in range(n):
            t0=a0+(a1-a0)*((b+(e-b)*i/n)-lo)/(hi-lo); t1=a0+(a1-a0)*((b+(e-b)*(i+1)/n)-lo)/(hi-lo); d.line([pol(u,v,r*.965,t0),pol(u,v,r*.965,t1)],fill=c,width=int(5*S))
    k=lo
    while k<=hi+1e-6:
        a=a0+(a1-a0)*(k-lo)/(hi-lo); ismaj=abs((k-lo)/maj-round((k-lo)/maj))<1e-6; tick(u,v,r*(.80 if ismaj else .87),r*.94,a,3.2 if ismaj else 1.6)
        if ismaj: p=pol(u,v,r*.63,a); text(p[0]/W,1-p[1]/H,fmt(int(round(k))),fs)
        k+=mnr
    if title: text(u,v-r/.35*.42,title,ts)
# heading ring drawn blank: the card itself turns, so it is a separate texture below
ell(.215,.775,.058,fill=(14,15,16))
dial(.785,.775,.056,0,20,5,1,fs=30,title='KM/HR',ts=17,arcs=(((200,60,36),18,20),))
dial(.125,.435,.034,0,120,40,10,fs=21,title='AMP-HR',ts=12); dial(.375,.435,.034,0,100,20,5,fs=19,title='VOLTS',ts=12,arcs=(((70,170,80),66,82),((200,60,36),0,40)))
dial(.625,.435,.034,0,180,60,20,fs=19,title='BATT °F',ts=12,arcs=(((200,60,36),125,180),((60,120,200),0,40))); dial(.875,.435,.034,200,500,100,50,fs=18,title='MOTOR °F',ts=11,arcs=(((200,60,36),400,500),))
for v,t in ((.938,'BEARING'),(.828,'DISTANCE'),(.718,'RANGE')): text(.5,v,t,17)
text(.5,.612-.015,'KM',14); text(.215,.592,'HEADING',18); text(.785,.592,'SPEED',18)
for (u,t) in ((.125,'1        2'),(.375,'VOLTS X 1/2  AMPS')): pass
d.line([(X(.03),Y(.325)),(X(.97),Y(.325))],fill=(150,150,144),width=2*S); d.line([(X(.03),Y(.145)),(X(.97),Y(.145))],fill=(150,150,144),width=2*S)
def br(u0,u1,v,t): d.line([(X(u0),Y(v-.012)),(X(u0),Y(v)),(X(u1),Y(v)),(X(u1),Y(v-.012))],fill=(200,200,190),width=2*S); q=len(t)*.0058; d.rectangle([X((u0+u1)/2-q),Y(v+.012),X((u0+u1)/2+q),Y(v-.012)],fill=(54,57,60)); text((u0+u1)/2,v,t,15)
br(.055,.205,.302,'STEER'); br(.275,.585,.302,'DRIVE POWER'); br(.635,.945,.302,'DRIVE ENABLE')
for u,t in zip((.09,.17),('FWD','REAR')): text(u,.268,t,13)
for u,t in zip((.31,.39,.47,.55,.67,.75,.83,.91),('LF','RF','LR','RR')*2): text(u,.268,t,14)
for u in (.09,.17,.31,.39,.47,.55,.67,.75,.83,.91): text(u,.178,'OFF',11)
for i,u in enumerate(np.linspace(.07,.93,14)): text(u,.118,('BAT 1','BUS A','BUS B','BAT 2','BUS C','BUS D','±15','AUX','NAV','LF','RF','LR','RR','TV')[i],11); text(u,.048,('40','40','40','40','40','40','5','10','5','25','25','25','25','7')[i],10,(180,180,172))
text(.5,.02,'LRV-6   MARIUS HILLS',10,(150,150,144))
# wear: dust in the corners, rubbed edges, small chips
a=np.asarray(im,float)/255; r=np.random.default_rng(2); n=Image.fromarray(np.uint8(r.random((64,64))*255)).resize((W,H),Image.BICUBIC).filter(ImageFilter.GaussianBlur(20*S)); n=np.asarray(n,float)/255; g=Image.fromarray(np.uint8(r.random((512,512))*255)).resize((W,H),Image.BICUBIC); g=np.asarray(g,float)/255
e=np.minimum(np.minimum(np.arange(W)[None,:],W-1-np.arange(W)[None,:])/W,np.minimum(np.arange(H)[:,None],H-1-np.arange(H)[:,None])/H); w=np.clip((.045-e)/.045,0,1)*.5+np.clip((n-.52)*3,0,1)*.28; a=a*(1-w[...,None]*.55)+np.array([.36,.34,.31])*w[...,None]*.55; a*=(.94+.12*g[...,None]); im=Image.fromarray(np.uint8(np.clip(a,0,1)*255)).resize((1024,1024),Image.LANCZOS); im.save(ROOT+'/public/data/panel.webp',quality=93,method=6)
# compass card, dusk gauge face, attitude face: 512 each on one strip
S=2; W=H=512*S; im2=Image.new('RGB',(1536,512))
def newface(bg): 
    global im,d,W,H; im=Image.new('RGB',(W,H),bg); d=ImageDraw.Draw(im)
def P(r,a): return (W/2+math.sin(math.radians(a))*r*W/2,H/2-math.cos(math.radians(a))*r*H/2)
def T(p,t,s,fill=(232,232,222),rot=0,fnt=fp): 
    f=ImageFont.truetype(fnt,int(s*S)); b=f.getbbox(t); q=Image.new('L',(b[2]-b[0]+20,b[3]-b[1]+20),0); ImageDraw.Draw(q).text((10-b[0],10-b[1]),t,font=f,fill=255); q=q.rotate(rot,expand=True,resample=Image.BICUBIC); im.paste(Image.new('RGB',q.size,fill),(int(p[0]-q.width/2),int(p[1]-q.height/2)),q)
newface((14,15,16))
for k in range(0,360,5): d.line([P(.94,k),P(.78 if k%30==0 else .85 if k%10==0 else .89,k)],fill=(232,232,222),width=int((4 if k%30==0 else 2)*S))
for k in range(0,360,30): T(P(.62,k),{0:'N',90:'E',180:'S',270:'W'}.get(k,str(k//10)),46 if k%90==0 else 34,rot=-k,fill=(240,150,60) if k==0 else (232,232,222))
im2.paste(im.resize((512,512),Image.LANCZOS),(0,0))
hand='/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf'
newface((214,208,190))
for i in range(28):
    t=i/28; c=(int(30+150*t),int(32+120*t),int(48+50*t)); a0=-130+260*i/28; d.pieslice([W*.04,H*.04,W*.96,H*.96],a0-90,a0+260/28-90+1,fill=c)
d.ellipse([W*.20,H*.20,W*.80,H*.80],fill=(214,208,190))
for m,a in ((0,-130),(100,-65),(200,0),(300,65),(400,130)): d.line([P(.60,a),P(.93,a)],fill=(20,20,22),width=5*S); T(P(.46,a),str(m),40,(20,20,22),fnt=hand)
for k in range(17): a=-130+260*k/16; d.line([P(.80,a),P(.93,a)],fill=(20,20,22),width=2*S)
T((W/2,H*.555),'DARK',50,(170,30,20),fnt=hand); T((W/2,H*.64),'METERS',24,(30,30,32),fnt=hand); im2.paste(im.resize((512,512),Image.LANCZOS),(512,0))
newface((14,15,16)); d.pieslice([W*.04,H*.04,W*.96,H*.96],0,180,fill=(60,46,34)); d.pieslice([W*.04,H*.04,W*.96,H*.96],180,360,fill=(20,24,30))
for k in range(-25,30,5): a=90-k*2.6; d.line([P(.78 if k%10 else .70,a),P(.93,a)],fill=(232,232,222),width=(3 if k%10 else 5)*S); 
for k in (-20,-10,0,10,20): T(P(.56,90-k*2.6),str(abs(k)),34)
T(P(.62,-60),'U',40); T(P(.62,-120),'D',40); im2.paste(im.resize((512,512),Image.LANCZOS),(1024,0))
im2.save(ROOT+'/public/data/faces.webp',quality=92,method=6); W0=Image.new('RGB',(1536,1536)); W0.paste(Image.open(ROOT+'/public/data/panel.webp'),(256,0)); W0.paste(im2,(0,1024)); W0.resize((1000,1000)).save('/tmp/panel.jpg')
