import os, json, hmac, base64, re, io, hashlib, threading, tempfile, mimetypes
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from PIL import Image
ROOT=Path(__file__).resolve().parent
DATA=Path(os.environ.get('HY_DATA_DIR',ROOT/'data')); DATA.mkdir(parents=True,exist_ok=True)
UPLOAD=DATA/'images';UPLOAD.mkdir(exist_ok=True)
STATE=DATA/'state.json'; LOCK=threading.Lock()
PASSWORD=os.environ.get('HY_ADMIN_PASSWORD',''); USER=os.environ.get('HY_ADMIN_USER','admin'); ORIGIN=os.environ.get('HY_PUBLIC_ORIGIN','http://localhost:8080').rstrip('/')
def state():return json.loads((STATE if STATE.exists() else ROOT/'seed.json').read_text())
def picture(v):
 if re.fullmatch(r'/images/[a-f0-9]{24}\.webp',v):
  if not (ROOT/v[1:]).is_file() and not (UPLOAD/Path(v).name).is_file():raise ValueError('Ảnh không tồn tại')
  return v
 m=re.fullmatch(r'data:image/(?:png|jpeg|webp);base64,([A-Za-z0-9+/=]+)',v)
 if not m:raise ValueError('Ảnh không hợp lệ')
 raw=base64.b64decode(m[1],validate=True)
 if len(raw)>12_000_000:raise ValueError('Ảnh quá lớn')
 im=Image.open(io.BytesIO(raw));im.thumbnail((1500,1500)); buf=io.BytesIO();im.convert('RGB').save(buf,'WEBP',quality=85); b=buf.getvalue(); name=hashlib.sha256(b).hexdigest()[:24]+'.webp';(UPLOAD/name).write_bytes(b);return '/images/'+name
class Handler(BaseHTTPRequestHandler):
 def send(self,status,b,typ='application/json',cache='no-store',challenge=False):
  self.send_response(status);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(len(b)));self.send_header('Cache-Control',cache);self.send_header('X-Content-Type-Options','nosniff');self.send_header('X-Frame-Options','DENY');self.send_header('Referrer-Policy','strict-origin-when-cross-origin');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'self'")
  if challenge:self.send_header('WWW-Authenticate','Basic realm="HY Admin", charset="UTF-8"')
  self.end_headers();self.wfile.write(b)
 def auth(self):
  expected='Basic '+base64.b64encode(f'{USER}:{PASSWORD}'.encode()).decode()
  return bool(PASSWORD) and hmac.compare_digest(self.headers.get('Authorization',''),expected)
 def deny(self):self.send(401,b'{"error":"Unauthorized"}',challenge=True)
 def do_GET(self):
  path=urlsplit(self.path).path
  if path=='/admin' and not self.auth():return self.deny()
  if path in ('/','/admin','/index.html'):
   import html
   b=(ROOT/'index.html').read_text().replace('__PUBLIC_ORIGIN__',html.escape(ORIGIN,quote=True));return self.send(200,b.encode(),'text/html; charset=utf-8')
  if path=='/api/state':return self.send(200,json.dumps(state(),ensure_ascii=False).encode())
  if re.fullmatch(r'/images/[a-f0-9]{24}\.webp',path):
   f=ROOT/path[1:];f=f if f.exists() else UPLOAD/Path(path).name
   if f.is_file():return self.send(200,f.read_bytes(),'image/webp','public, max-age=31536000, immutable')
  self.send(404,b'Not found','text/plain')
 def do_POST(self):
  if self.path!='/api/state':return self.send(404,b'{}')
  if not self.auth():return self.deny()
  if self.headers.get('Origin')!=ORIGIN or self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(403,b'{}')
  try:
   n=int(self.headers.get('Content-Length','0'))
   if not 0<n<=80_000_000:raise ValueError('Dung lượng không hợp lệ')
   v=json.loads(self.rfile.read(n)); assert isinstance(v['items'],list) and isinstance(v['rules'],dict) and isinstance(v['pins'],dict) and isinstance(v['lineInfo'],dict)
   for x in v['items']:
    assert x['line'] in v['rules'];x['src']=picture(x['src']);x['gallery']=[picture(a) for a in x.get('gallery',[])];
    if x.get('kind')!='Thiệp cưới':x['hidden']=True
   v['siteSettings']['logo']=picture(v['siteSettings']['logo'])
   b=json.dumps(v,ensure_ascii=False).encode()
   with LOCK:
    with tempfile.NamedTemporaryFile(dir=DATA,delete=False) as f:f.write(b); name=f.name
    os.replace(name,STATE)
   self.send(200,b)
  except Exception as e:self.send(400,json.dumps({'error':str(e)},ensure_ascii=False).encode())
if __name__=='__main__':
 if len(PASSWORD)<12:raise SystemExit('Set HY_ADMIN_PASSWORD (at least 12 characters)')
 ThreadingHTTPServer(('0.0.0.0',int(os.environ.get('PORT','8080'))),Handler).serve_forever()
