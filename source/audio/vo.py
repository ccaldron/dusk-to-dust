import os; ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import sys,os,time; sys.path.insert(0,ROOT+'/audio'); from lines import L as L1; from lines2 import L as L2; from lines3 import L as L3; L={**L1,**L2,**L3}
import numpy as np, soundfile as sf, onnxruntime as ort
from kokoro_onnx import Kokoro
T=os.environ['KOKORO_DIR']+'/'; k=Kokoro(T+'kokoro-v1.0.onnx',T+'voices-v1.0.bin'); O=ROOT+'/audio/raw/'
V={'B':('am_michael',1.08),'H':('af_bella',1.06),'O':('am_puck',1.08),'b':('am_michael',.98),'o':('am_puck',1.0),'x':('am_santa',1.0)}
t0=time.time(); n=0; only=sys.argv[1:] 
for i,(s,t,_) in L.items():
    if only and i not in only: continue
    if not only and os.path.exists(O+i+'.wav'): continue
    v,sp=V[s]; a,sr=k.create(t,voice=v,speed=sp,lang='en-us'); sf.write(O+i+'.wav',a,sr); n+=1; print(i,'%.1fs'%(len(a)/sr),'%.0f'%(time.time()-t0),flush=True)
print('done',n)
