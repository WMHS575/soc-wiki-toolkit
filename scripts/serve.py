import argparse,sys,threading,webbrowser
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
import uvicorn

if __name__=='__main__':
    p=argparse.ArgumentParser(description='Start localhost Wiki using the current frontend style')
    p.add_argument('--port',type=int,default=8000);p.add_argument('--host',default='127.0.0.1');p.add_argument('--no-browser',action='store_true')
    a=p.parse_args()
    if not a.no_browser:threading.Timer(1.5,lambda:webbrowser.open('http://127.0.0.1:'+str(a.port)+'/wiki')).start()
    uvicorn.run('portal:app',host=a.host,port=a.port,workers=1)
