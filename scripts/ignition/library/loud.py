"""adds the measured loudness (K-weighted, dB) of every sound to library.json, so the page can set levels by ear-loudness instead of guessing"""
import json,numpy as np
from scipy.signal import lfilter
D="/home/claude/gearbroz-garage/assets/audio/engines"
def K(x):
    b1,a1=[1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585]; b2,a2=[1,-2,1],[1,-1.99004745483398,.99007225036621]
    return lfilter(b2,a2,lfilter(b1,a1,x,axis=0),axis=0)
def L(x): return float(-.691+10*np.log10((K(x)**2).mean(0).sum()+1e-12)) if x.shape[1]>1 else float(-.691+10*np.log10((K(x)**2).mean()+1e-12))
def run():
  for car in('mustang','brz'):
    p=f'{D}/{car}/library.json'; j=json.load(open(p))
    for k,v in j['sounds'].items():
        x=__import__('qc').dec(f'{D}/{car}/{v["file"]}')
        if v.get('len'): v['db']=round(L(np.concatenate([x[v['at']:v['at']+v['len']]]*2)[-v['len']:]),1)
        elif k.startswith('start_'): v['db']=round(L(x[-int(48000*1.1):-int(48000*.3)]),1); i=int(v['crank']*48000); v['pk']=[round(L(x[i:i+24000]),1),round(L(x[:i]),1)]
        elif k=='stop': v['db']=round(L(x[:9600]),1)
        else: v['db']=round(max(L(x[i:i+9600]) for i in range(0,max(1,len(x)-9600),4800)),1)
    json.dump(j,open(p,'w'),separators=(',',':')); print(car,{k:(v['db'],v.get('pk')) for k,v in j['sounds'].items()})
if __name__=='__main__': run()
