"""Developer-only display check: feeds the same engine speed to both cluster layouts and reads the drawn pixels back."""
import json,sys,math; from q import ask
JS=r"""(async()=>{const {TACH,trackX,CL}=await import('/assets/js/explore/brz-displays.js');const car=GBG.brz.car,c=GBG.brz.cab.cluster.canvas,g=c.getContext('2d',{willReadFrequently:true}),k=c.width/CL.w,out=[];const px=(x,y)=>{const d=g.getImageData(Math.round((x-CL.x)*k),Math.round((y-CL.y)*k),1,1).data;return d[0]+d[1]+d[2]};
 car.settle();car.do('press');car.do('press');__q.step(50,80);
 for(const track of [false,true]){car.S.track=track;car.changed();for(const rpm of [0,2000,4000,6000,7000]){car.bench(rpm);__q.step(50,40);let got;
  if(!track){let last=null;for(let a=180.5;a<=455;a+=.25){const t=a*Math.PI/180;const v=px(TACH.cx+139*Math.sin(t),TACH.cy-139*Math.cos(t));if(v>560)last=a}got=last==null?0:(last-180)/.03}
  else{const T=TACH.track;let last=null;for(let x=584;x<905;x+=.5){const v=px(x,T.y0-9);if(v>430)last=x}if(last==null)got=0;else{let lo=0,hi=9000;for(let i=0;i<40;i++){const m=(lo+hi)/2;trackX(m)<last?lo=m:hi=m}got=lo}}
  out.push({layout:track?'TRACK':'Normal',rpm,shown:Math.round(got),state:Math.round(car.S.rpmShown),mph:car.S.mph})}}
 car.bench(null);car.settle();return out})()"""
r=ask(dict(ev=[['js',JS]]),300); 
if 'error' in r: raise SystemExit(r['error'])
R=r['ev'][0]; json.dump(R,open(sys.argv[1],'w'),indent=1)
for q in R: tol=60 if q['layout']=='Normal' else 260; q['ok']=abs(q['shown']-q['rpm'])<=tol; print(q)
print(all(q['ok'] for q in R))
