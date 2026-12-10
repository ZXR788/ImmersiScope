"""Start the offline demonstration. Python standard library only."""
import argparse,functools,http.server,threading,webbrowser
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--port',type=int,default=8080);p.add_argument('--no-browser',action='store_true');a=p.parse_args()
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(Path(__file__).resolve().parent/'web'))
try:server=http.server.ThreadingHTTPServer(('127.0.0.1',a.port),handler)
except OSError as e:raise SystemExit(f'Port unavailable: {e}. Try python3 start.py --port 8081')
url=f'http://127.0.0.1:{a.port}';print(f'ImmersiScope: {url}\nCtrl+C to stop.',flush=True)
if not a.no_browser:threading.Timer(.5,lambda:webbrowser.open(url)).start()
try:server.serve_forever()
except KeyboardInterrupt:pass
finally:server.server_close()
