import os
import uvicorn
if __name__=='__main__':
    mode=os.getenv('DOCUMIND_MODE','local')
    host=os.getenv('HOST','127.0.0.1' if mode=='local' else '0.0.0.0')
    if mode=='local' and host not in ('127.0.0.1','localhost','::1'):raise SystemExit('Local demo must bind to loopback.')
    uvicorn.run('server.app:app',host=host,port=int(os.getenv('PORT','5098')))
