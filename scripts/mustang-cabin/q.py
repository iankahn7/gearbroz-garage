import json,sys,time,os
def ask(q,timeout=600):
    q=json.loads(json.dumps(q)); [s.__setitem__('o',os.path.abspath(s['o'])) for s in q.get('shots',[])]; n=f"{time.time():.3f}.json"; json.dump(q,open('/tmp/cab/'+n,'w')); os.rename('/tmp/cab/'+n,'/tmp/cab/req/'+n); t=time.time()
    while time.time()-t<timeout:
        if os.path.exists('/tmp/cab/res/'+n): r=json.load(open('/tmp/cab/res/'+n)); os.remove('/tmp/cab/res/'+n); return r
        time.sleep(.1)
    raise TimeoutError
