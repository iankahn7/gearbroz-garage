import json,subprocess,numpy as np
D='/home/claude/gearbroz-garage/assets/audio/engines'
def dec(p):
    c=2 if json.loads(subprocess.run(['ffprobe','-v','error','-show_streams','-of','json',p],capture_output=True,text=True).stdout)['streams'][0]['channels']==2 else 1
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-'],capture_output=True).stdout,'<f4').reshape(-1,c).astype(float)
if __name__=="__main__":
  for car in("mustang","brz"):
      j=json.load(open(f'{D}/{car}/library.json')); W={}
      print('==',car)
      for k,v in j['sounds'].items():
          x=dec(f'{D}/{car}/{v["file"]}'); extra=len(x)-v['n']; off=0 if extra<600 else 1105; pk=np.abs(x).max(); W[k]=(x,off)
          if v.get('len'):
              a=v['at']+off; L=v['len']; s=x[a:a+L]; e=x[a+L:a+L+2000]; 
              seam=np.abs(e-s[:2000]).max()/np.sqrt((s**2).mean()); jump=np.abs(x[a+L-1]-x[a]).max(); typ=np.abs(np.diff(s,axis=0)).max()
              # slow loudness wobble inside the loop
              m=(s**2).mean(1); w=int(.12*48000); q=np.array([m[i:i+w].mean() for i in range(0,L-w,w)]); wob=10*np.log10(q.max()/q.min())
              print(f'{k:12s} extra {extra:5d} pk {pk:.2f} rms {np.sqrt((s**2).mean()):.3f} seam/rms {seam:.3f} jump {jump:.3f} (max step {typ:.3f}) wobble {wob:.1f} dB')
          else: print(f'{k:12s} extra {extra:5d} pk {pk:.2f} len {len(x)/48000:.2f}s')
      # neighbouring bands added at the same crank angle: level at the halfway point against the average of both
      def res(k,n=720*0+4096):
          v=j['sounds'][k]; x,off=W[k]; s=x[v['at']+off:v['at']+off+v['len']].mean(1); return s,v['cyc']
      q=4 if car=='mustang' else 2
      for st in('on','off','cabin','mech','intake'):
          ks=[k for k in j['sounds'] if k.startswith(st+'_')]
          for a,b in zip(ks,ks[1:]):
              A,ca=res(a); B,cb=res(b); FA=np.fft.rfft(A)[q*2*ca]/len(A); FB=np.fft.rfft(B)[q*2*cb]/len(B); print(f'{a}->{b} firing order phase gap {np.degrees(np.angle(FA/FB)):.0f}deg, blend {20*np.log10(abs(.5*FA+.5*FB)/((abs(FA)+abs(FB))/2)):.1f} dB',end=' | ')
          print()
