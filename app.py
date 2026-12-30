#!/usr/bin/env python3
"""OfferCheck AI - stdlib HTTP server."""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from checker import check
import db
ROOT=os.path.dirname(os.path.abspath(__file__))
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def _send(self,code,body,ctype="application/json"):
        b=body if isinstance(body,bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type",ctype); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path in ("/","/index.html"):
            return self._send(200,open(os.path.join(ROOT,"static/index.html"),"rb").read(),"text/html; charset=utf-8")
        if self.path=="/api/health": return self._send(200,json.dumps({"ok":True,"app":"OfferCheck AI"}))
        if self.path=="/api/history": return self._send(200,json.dumps(db.history()))
        if self.path.startswith("/static/"):
            p=os.path.join(ROOT,self.path.lstrip("/"))
            if os.path.isfile(p):
                ct="text/css" if p.endswith(".css") else "application/javascript"
                return self._send(200,open(p,"rb").read(),ct)
        return self._send(404,json.dumps({"error":"not found"}))
    def do_POST(self):
        if self.path!="/api/check": return self._send(404,json.dumps({"error":"not found"}))
        try:
            n=int(self.headers.get("Content-Length",0)); data=json.loads(self.rfile.read(n) or b"{}")
            text=(data.get("text") or "").strip()
            if len(text)>20000: raise ValueError("Message too long (max 20000 characters).")
            result=check(text); result["id"]=db.save(text,result)
            return self._send(200,json.dumps(result))
        except ValueError as e: return self._send(422,json.dumps({"error":str(e)}))
        except Exception as e: return self._send(500,json.dumps({"error":str(e)}))
if __name__=="__main__":
    port=int(os.environ.get("PORT","8000"))
    print(f"OfferCheck AI at http://localhost:{port}")
    ThreadingHTTPServer(("0.0.0.0",port),H).serve_forever()
