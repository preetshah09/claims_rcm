"""Local dashboard with refresh from SQLite or real PostgreSQL/dbt output."""
import argparse, sys, subprocess, threading
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
ROOT=Path(__file__).resolve().parent
lock=threading.Lock()
class Handler(SimpleHTTPRequestHandler):
    def __init__(self,*a,**kw): super().__init__(*a,directory=str(ROOT),**kw)
    def do_POST(self):
        if self.path != '/refresh': self.send_error(404); return
        if self.headers.get('Origin') not in (None, f'http://127.0.0.1:{self.server.server_port}',f'http://localhost:{self.server.server_port}'):
            self.send_error(403);return
        try:
            with lock:
                subprocess.run([sys.executable,str(ROOT/'build.py')]+(['--postgres'] if self.server.postgres else []),check=True,cwd=ROOT)
            self.send_response(303);self.send_header('Location','/index.html');self.end_headers()
        except subprocess.CalledProcessError: self.send_error(500,'Refresh failed; inspect terminal output.')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--postgres',action='store_true');p.add_argument('--port',type=int,default=8000);a=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',a.port),Handler);server.postgres=a.postgres
    print(f'Dashboard: http://127.0.0.1:{a.port} (Ctrl+C to stop)');server.serve_forever()
