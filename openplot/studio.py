import asyncio
from .link import Link
from .handoff import handoff
from threading import Thread
from http.server import ThreadingHTTPServer
link=Link()
lock=asyncio.Lock()
import asyncio,json,secrets,webbrowser,os
from pathlib import Path
from http.server import BaseHTTPRequestHandler,HTTPServer
from .diagnose import describe_services,select_devices,label,save_report
from .check import repeat,summary
from . import __version__
from datetime import datetime,timezone

devices=[]
token=secrets.token_urlsafe()
async def action(path):
    if path=="status": return link.status()
    if lock.locked(): raise RuntimeError("Another action is running")
    async with lock:
        if path=="testfile": return await handoff(link)
        if path=="disconnect": return await link.close()
        if link.status()["active"]: raise RuntimeError("Disconnect first")
        return await request_action(path)

async def request_action(path):
    from bleak import BleakScanner,BleakClient
    if path.startswith("connect/") and path[8:].isdigit():
        return await link.connect(devices[int(path[8:])][0],BleakClient)
    if path=='scan':
        devices.clear()
        devices.extend(select_devices(await BleakScanner.discover(timeout=8,return_adv=True)))
        return [f"{label(d,a)} · {a.rssi} dBm" for d,a in devices]
    if path.startswith('check/') and path[6:].isdigit():
        dev,_=devices[int(path[6:])]
        runs=await repeat(dev,BleakClient,describe_services)
        data=dict(openplot_version=__version__,created_utc=datetime.now(timezone.utc).isoformat(),
                  runs=runs,summary=summary(runs),mode='standard_device_information_only')
        data['filename']=save_report(data,Path('diagnostics')).name
        return data
    raise ValueError()

class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def reply(self,body,mime):
        self.send_response(200)
        self.send_header('Content-Type',mime+'; charset=utf-8')
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Security-Policy',"default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src blob:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path!='/' or self.headers.get('Host')!=host: return self.send_error(404)
        self.reply(Path(__file__).with_name('studio.html').read_bytes().replace(b'__TOKEN__',token.encode()),'text/html')
    def do_POST(self):
        if self.headers.get('Host')!=host or self.headers.get('X-OpenPlot')!=token or self.headers.get('Origin')!='http://'+host:
            return self.send_error(403)
        try: result=asyncio.run_coroutine_threadsafe(action(self.path[1:]),loop).result(210)
        except Exception as e: result={'error':type(e).__name__+' '+str(e)}
        self.reply(json.dumps(result).encode(),'application/json')

if __name__=='__main__':
    loop=asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        host='127.0.0.1:'+str(server.server_port)
        print('http://'+host+' · Press Ctrl+C to quit',flush=True)
        if not os.getenv('OPENPLOT_TEST'): webbrowser.open('http://'+host)
        Thread(target=server.serve_forever,daemon=True).start()
        try: loop.run_forever()
        except KeyboardInterrupt: pass
        finally:
            server.shutdown()
            for task in asyncio.all_tasks(loop): task.cancel()
            loop.run_until_complete(asyncio.gather(*asyncio.all_tasks(loop),return_exceptions=True))
            loop.run_until_complete(link.close())
            loop.close()
