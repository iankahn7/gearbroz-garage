import json,sys,time,os
ROOT=os.environ.get('Q','/tmp/mus')
def ask(q,timeout=600):
    q=json.loads(json.dumps(q)); [s.__setitem__('o',os.path.abspath(s['o'])) for s in q.get('shots',[])]; n=f"{time.time():.3f}.json"; json.dump(q,open(ROOT+'/'+n,'w')); os.rename(ROOT+'/'+n,ROOT+'/req/'+n); t=time.time()
    while time.time()-t<timeout:
        if os.path.exists(ROOT+'/res/'+n): r=json.load(open(ROOT+'/res/'+n)); os.remove(ROOT+'/res/'+n); return r
        time.sleep(.008)
    raise TimeoutError
