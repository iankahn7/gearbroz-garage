# run.py '<json list of events>' [reload]  -> prints results. Shots go to the given paths.
import sys,json; from q import ask
r=ask(dict(ev=json.loads(sys.argv[1]),reload=len(sys.argv)>2 and sys.argv[2]=='reload'),1500); print(json.dumps(r)[:int(__import__('os').environ.get('N','2500'))])
