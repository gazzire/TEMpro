#!/usr/bin/env python3
"""Preco do seu tempo: quanto voce ganha por hora em cada cliente.

Uso: python3 tempo.py  ->  http://localhost:8767
Sem dependencias, so Python 3 padrao. Dados em tempo-dados.json.
"""
import json
import os
import secrets
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

BASE = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(BASE, "tempo-dados.json")
LOCK = threading.Lock()


def load():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {"target": 100.0, "entries": [], "running": None}


def save(state):
    tmp = STATE_FILE + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(state, f, ensure_ascii=False, indent=1)
    os.replace(tmp, STATE_FILE)


STATE = load()


def report(state):
    clients = {}
    for e in state["entries"]:
        c = clients.setdefault(e["client"], {"client": e["client"],
                                              "seconds": 0, "received": 0.0,
                                              "jobs": 0})
        c["seconds"] += e["seconds"]
        c["received"] += e.get("received", 0)
        c["jobs"] += 1
    out = []
    for c in clients.values():
        hours = c["seconds"] / 3600
        c["hours"] = round(hours, 2)
        c["per_hour"] = round(c["received"] / hours, 2) if hours else 0
        c["verdict"] = ("prejuizo" if c["per_hour"] < state["target"]
                        else "saudavel")
        out.append(c)
    return sorted(out, key=lambda c: c["per_hour"])


PAGE = r"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Price of Your Time</title>
<style>body{font-family:system-ui,sans-serif;margin:0;background:#111;color:#eee}
main{max-width:860px;margin:auto;padding:20px}
.card{background:#1c1c1c;border:1px solid #333;border-radius:14px;padding:16px;margin:14px 0}
input,button{font-size:17px;padding:12px;border-radius:9px;border:1px solid #444;background:#222;color:#eee}
button{background:#e8e8e8;color:#111;font-weight:800;cursor:pointer}
#big{width:100%;font-size:26px;padding:24px;background:#d33;color:#fff;border:0;border-radius:16px}
.bad{color:#f66}.good{color:#6f6}.item{border-left:4px solid #888;padding:8px 12px;margin:8px 0;background:#181818}
</style></head><body><main>
<p style="text-align:right"><button onclick="toggleLang()">Português</button></p>
<h1 id="title">Price of Your Time</h1>
<p id="slogan">How much you really earn per hour, client by client.</p>
<section class="card">
<input id="client" placeholder="Client" style="width:60%">
<input id="job" placeholder="Job" style="width:35%">
<p><button id="big" onclick="toggle()">▶ START</button></p>
<p id="clock"></p>
<input id="received" placeholder="Received (R$)" type="number" step="0.01">
<button onclick="finish()">Finish and save</button>
</section>
<section class="card"><h2 id="reportTitle">Report: who pays your time</h2>
<p>Target per hour (R$): <input id="target" type="number" value="100" onchange="setTarget()">
</p><div id="report"></div></section>
<script>
let started=null,timer=null,lang='en';
function toggleLang(){lang=lang==='en'?'pt':'en';
 document.getElementById('title').textContent=lang==='en'?'Price of Your Time':'Preço do Seu Tempo';
 document.getElementById('slogan').textContent=lang==='en'?'How much you really earn per hour, client by client.':'Quanto você realmente ganha por hora, cliente por cliente.';
 document.getElementById('reportTitle').textContent=lang==='en'?'Report: who pays your time':'Relatório: quem paga seu tempo';}
function toggle(){const b=document.getElementById('big');
 if(started){return}
 started=Date.now();b.textContent='● WORKING...';
 timer=setInterval(()=>{const s=Math.floor((Date.now()-started)/1000);
  document.getElementById('clock').textContent=Math.floor(s/3600)+'h '+Math.floor(s%3600/60)+'m '+(s%60)+'s'},1000)}
async function finish(){if(!started)return alert('Start first');
 const seconds=Math.max(1,Math.round((Date.now()-started)/1000));
 await fetch('/api/entry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
  client:document.getElementById('client').value||'Client',
  job:document.getElementById('job').value,seconds,
  received:parseFloat(document.getElementById('received').value||0)})});
 started=null;clearInterval(timer);document.getElementById('big').textContent='▶ START';
 document.getElementById('clock').textContent='';load()}
async function setTarget(){await fetch('/api/target',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({target:parseFloat(document.getElementById('target').value||0)})});load()}
async function load(){const r=await (await fetch('/api/report')).json();
 document.getElementById('report').innerHTML=r.map(c=>'<div class="item"><b>'+c.client+'</b> | '+c.hours+'h | R$ '+c.received.toFixed(2)+
 ' | <b class="'+(c.verdict==='prejuizo'?'bad':'good')+'">R$ '+c.per_hour.toFixed(2)+'/h '+(c.verdict==='prejuizo'?'⚠ below target':'✓')+'</b></div>').join('')
 ||'<p>No work recorded yet.</p>'}
load();
</script></main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send_body(self, body, ctype="application/json"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            return self.send_body(PAGE, "text/html; charset=utf-8")
        if path == "/api/report":
            return self.send_body(report(STATE))
        return self.send_body({"erro": "não encontrado"})

    def do_POST(self):
        path = urlparse(self.path).path
        data = json.loads(self.rfile.read(
            int(self.headers.get("Content-Length", 0))) or b"{}")
        with LOCK:
            if path == "/api/entry":
                STATE["entries"].append({
                    "id": secrets.token_urlsafe(6),
                    "client": data.get("client", "Client"),
                    "job": data.get("job", ""),
                    "seconds": int(data.get("seconds", 0)),
                    "received": float(data.get("received", 0)),
                    "at": time.time()})
            elif path == "/api/target":
                STATE["target"] = float(data.get("target", 100))
            save(STATE)
        return self.send_body({"ok": True, "report": report(STATE)})


if __name__ == "__main__":
    print("Price of Your Time: http://localhost:8767")
    ThreadingHTTPServer(("0.0.0.0", 8767), Handler).serve_forever()
