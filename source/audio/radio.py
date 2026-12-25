import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
# Runs every line through its radio, encodes, and packs one file with an index.
import sys,os,json,subprocess; sys.path.insert(0,ROOT+'/audio'); from lines import L as L1; from lines2 import L as L2; from lines3 import L as L3
import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,lfilter
R=ROOT+'/audio/raw/'; O=ROOT+'/public/data/'; SR=24000
bp=lambda x,a,b,o:sosfilt(butter(o,[a/(SR/2),b/(SR/2)],'band',output='sos'),x)
def comp(x,th,ratio,at=.004,re=.09):
    e=0;g=np.empty_like(x);a=np.exp(-1/(SR*at));r=np.exp(-1/(SR*re)); ax=np.abs(x)
    for i,v in enumerate(ax): e=a*e+(1-a)*v if v>e else r*e+(1-r)*v; g[i]=1 if e<th else (th/e)**(1-1/ratio)
    return x*g
def sheet(L,name):
  idx={};blob=b'';tot=0
  for i,(who,text,sub) in L.items():
      x,sr=sf.read(R+i+'.wav'); assert sr==SR; x=x.astype(float); nz=np.nonzero(np.abs(x)>.01)[0]; x=x[max(0,nz[0]-600):nz[-1]+1800]; x/=np.sqrt((x**2).mean())+1e-9; rng=np.random.default_rng(abs(hash(i))%2**32)
      if who in 'box':
          y=bp(x,75,10500,1); y=comp(y*.30,.18,3); k=int(.012*SR); y=np.r_[np.zeros(int(.05*SR)),y,np.zeros(int(.10*SR))]; dl=int(.021*SR); y=y+.10*np.r_[np.zeros(dl),y[:-dl]]; y=y/np.abs(y).max()*.86
          m=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','56k','-f','mp3','-'],input=(np.clip(y,-1,1)*32767).astype('<i2').tobytes(),capture_output=True,check=True).stdout
          idx[i]=[len(blob),len(m),round(len(y)/SR,2),who,text.replace(' ... ',' ').replace('... ','').strip()]; blob+=m; tot+=len(y)/SR; continue
      lo,hi,ns,dr={'B':(260,3900,.010,1.5),'H':(360,3000,.026,2.1),'O':(400,2800,.034,2.4)}[who]
      y=bp(x,lo,hi,3); pk=sosfilt(butter(1,[1300/(SR/2),2500/(SR/2)],'band',output='sos'),y); y=y+.55*pk; y=comp(y*.32,.16,5); y=np.tanh(y*dr*1.6)/1.6; y=bp(y,lo*.9,hi*1.05,2)
      n=len(y); T=np.arange(n)/SR; fl=1+(.05 if who!='B' else .02)*np.interp(T,np.linspace(0,T[-1],24),rng.normal(size=24)); y=y*fl
      pre=int(.10*SR); post=int(.14*SR); y=np.r_[np.zeros(pre),y,np.zeros(post)]; hiss=bp(rng.normal(size=len(y)),300,3400,2)*ns; cr=(rng.random(len(y))<(.00012 if who!='B' else .00003))*rng.normal(size=len(y))*.5; y=y+hiss+bp(cr,500,3000,1); k=int(.012*SR); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k)
      if who!='B':
          def tone(f): m=int(.25*SR); w=np.sin(2*np.pi*f*np.arange(m)/SR)*.085; q=int(.006*SR); w[:q]*=np.linspace(0,1,q); w[-q:]*=np.linspace(1,0,q); return w
          y=np.r_[tone(2525),y,tone(2475)] if who=='H' else y
      y=y/np.abs(y).max()*.80 if np.abs(y).max()>.80 else y; y=np.clip(y*.92,-1,1)
      m=subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','40k','-f','mp3','-'],input=(y*32767).astype('<i2').tobytes(),capture_output=True,check=True).stdout
      idx[i]=[len(blob),len(m),round(len(y)/SR,2),who,text.replace(' ... ',' ').replace('... ','').strip()]; blob+=m; tot+=len(y)/SR
  open(O+name+'.bin','wb').write(blob); json.dump(idx,open(O+name+'.json','w'),separators=(',',':'),ensure_ascii=False); print(len(idx),'lines %.0fs'%tot,len(blob)//1024,'KB')
import sys
if len(sys.argv)<2 or 'voice' in sys.argv: sheet(L1,'voice')
if len(sys.argv)<2 or 'voice2' in sys.argv: sheet(L2,'voice2')

if len(sys.argv)<2 or 'voice3' in sys.argv: sheet(L3,'voice3')
