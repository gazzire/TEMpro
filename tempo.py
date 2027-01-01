#!/usr/bin/env python3
"""Preco do seu tempo: quanto voce ganha por hora em cada cliente.

Uso: python3 tempo.py  ->  http://localhost:8767
Sem dependencias, so Python 3 padrao. Dados em tempo-dados.json.
"""
import json
import os
import secrets
import socket
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from http.cookies import CookieError, SimpleCookie
from urllib.parse import parse_qs, urlparse

# No EXE, __file__ fica numa pasta temporaria apagada ao fechar: usar a pasta do EXE.
BASE = os.path.dirname(os.path.abspath(
    sys.executable if getattr(sys, "frozen", False) else __file__))
STATE_FILE = os.environ.get("TEMPRO_DADOS") or os.path.join(BASE, "tempo-dados.json")
PORT = int(os.environ.get("TEMPRO_PORT", 8767))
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
# Chave de acesso para quem entra pela rede (celular). No proprio computador nao pede.
STATE.setdefault("chave", secrets.token_urlsafe(9))

LOCKED = ('<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
          '<title>TEMpro</title><form action="/" style="font:18px system-ui;margin:40px">'
          '<p>Access key / Chave de acesso</p><input name="chave" autocomplete="off">'
          ' <button>OK</button></form>')


def same_key(given):
    return secrets.compare_digest(str(given).encode(), STATE["chave"].encode())


def lan_address():
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        try:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
        except OSError:
            return None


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
<meta name="viewport" content="width=device-width,initial-scale=1"><link rel="manifest" href="/manifest.webmanifest"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="TEMpro"><script>if('serviceWorker' in navigator)navigator.serviceWorker.register('/sw.js');</script>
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
<p id="clock" style="font-size:34px;font-weight:900"></p>
<p id="fare" style="font-size:54px;font-weight:900;color:#6f6;margin:6px 0">R$ 0,00</p>
<p>Rate (R$/hour): <input id="rate" type="number" value="100" style="width:110px">
<button id="flag" onclick="toggleFlag()">Flag 1</button></p>
<input id="received" placeholder="Received (R$)" type="number" step="0.01">
<button id="pause" onclick="togglePause()">Pause</button>
<button onclick="finish()">Finish and save</button>
</section>
<section class="card"><h2>Manual entry</h2>
<input id="mclient" placeholder="Client"><input id="mhours" placeholder="Hours" type="number" step="0.1">
<input id="mreceived" placeholder="Received (R$)" type="number" step="0.01">
<input id="mestimate" placeholder="Estimate hours" type="number" step="0.1">
<button onclick="manual()">Save manual</button><p id="warn"></p></section>
<section class="card"><h2 id="reportTitle">Report: who pays your time</h2>
<p>Target per hour (R$): <input id="target" type="number" value="100" onchange="setTarget()">
</p><div id="report"></div></section>
<script>
let started=null,timer=null,lang='en',flag=1,pausedAt=null,pausedTotal=0;
function togglePause(){const b=document.getElementById('pause');if(!started)return;if(pausedAt){pausedTotal+=Date.now()-pausedAt;pausedAt=null;b.textContent='Pause'}else{pausedAt=Date.now();b.textContent='Resume'}keep()}
function toggleFlag(){flag=flag===1?1.5:1;document.getElementById('flag').textContent=flag===1?'Flag 1':'Flag 2 (+50%)';keep()}
function toggleLang(){lang=lang==='en'?'pt':'en';
 document.getElementById('title').textContent=lang==='en'?'Price of Your Time':'Preço do Seu Tempo';
 document.getElementById('slogan').textContent=lang==='en'?'How much you really earn per hour, client by client.':'Quanto você realmente ganha por hora, cliente por cliente.';
 document.getElementById('reportTitle').textContent=lang==='en'?'Report: who pays your time':'Relatório: quem paga seu tempo';}
function toggle(){const b=document.getElementById('big');
 if(started){return}
 started=Date.now();keep();run()}
const FIELDS=['client','job','rate','received'];
function keep(){if(!started)return;const d={started,flag,pausedAt,pausedTotal};
 FIELDS.forEach(i=>d[i]=document.getElementById(i).value);
 localStorage.setItem('tempro-running',JSON.stringify(d))}
function restore(){let d;try{d=JSON.parse(localStorage.getItem('tempro-running'))}catch(e){}
 if(!d||!d.started)return;
 FIELDS.forEach(i=>document.getElementById(i).value=d[i]||'');
 if(d.flag!==flag)toggleFlag();
 pausedAt=d.pausedAt||null;pausedTotal=d.pausedTotal||0;
 if(pausedAt)document.getElementById('pause').textContent='Resume';
 started=d.started;run()}
function run(){document.getElementById('big').textContent='● WORKING...';
 timer=setInterval(()=>{const s=((pausedAt||Date.now())-started-pausedTotal)/1000;
  const rate=parseFloat(document.getElementById('rate').value||0)*flag;
  document.getElementById('clock').textContent=Math.floor(s/3600)+'h '+Math.floor(s%3600/60)+'m '+Math.floor(s%60)+'s';
  document.getElementById('fare').textContent='R$ '+(rate*s/3600).toFixed(2).replace('.',',');if(s>4*3600)document.getElementById('clock').textContent+=' ⚠ forgotten?'},200)}
async function finish(){if(!started)return alert('Start first');
 const seconds=Math.max(1,Math.round(((pausedAt||Date.now())-started-pausedTotal)/1000));
 await fetch('/api/entry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
  client:document.getElementById('client').value||'Client',
  job:document.getElementById('job').value,seconds,
  received:parseFloat(document.getElementById('received').value||(parseFloat(document.getElementById('rate').value||0)*flag*seconds/3600))})});
 started=null;pausedAt=null;pausedTotal=0;document.getElementById('pause').textContent='Pause';
 localStorage.removeItem('tempro-running');clearInterval(timer);document.getElementById('big').textContent='▶ START';
 document.getElementById('clock').textContent='';load()}
async function setTarget(){await fetch('/api/target',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({target:parseFloat(document.getElementById('target').value||0)})});load()}
async function manual(){const h=parseFloat(document.getElementById('mhours').value||0);
 const est=parseFloat(document.getElementById('mestimate').value||0);
 document.getElementById('warn').textContent=est&&h>est?'⚠ Over estimate by '+(h-est).toFixed(1)+'h':'';
 await fetch('/api/entry',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({
 client:document.getElementById('mclient').value||'Client',job:'manual',seconds:Math.round(h*3600),
 received:parseFloat(document.getElementById('mreceived').value||0)})});load()}
function esc(t){return String(t).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')}
async function load(){const r=await (await fetch('/api/report')).json();
 document.getElementById('report').innerHTML=r.map(c=>'<div class="item"><b>'+esc(c.client)+'</b> | '+c.hours+'h | R$ '+c.received.toFixed(2)+
 ' | <b class="'+(c.verdict==='prejuizo'?'bad':'good')+'">R$ '+c.per_hour.toFixed(2)+'/h '+(c.verdict==='prejuizo'?'⚠ below target':'✓')+'</b></div>').join('')
 ||'<p>No work recorded yet.</p>'}
document.querySelector('.card').addEventListener('input',keep);
restore();load();
</script></main></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def allowed(self):
        host = urlparse("//" + self.headers.get("Host", "")).hostname
        if (self.client_address[0] in ("127.0.0.1", "::1")
                and host in ("localhost", "127.0.0.1", "::1")):
            return True
        try:
            cookie = SimpleCookie(self.headers.get("Cookie", "")).get("tempro")
        except CookieError:
            return False
        return bool(cookie) and same_key(cookie.value)

    def send_body(self, body, ctype="application/json", status=200):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False).encode()
        elif isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = urlparse(self.path).path
        given = parse_qs(urlparse(self.path).query).get("chave", [""])[0]
        if path == "/" and given and same_key(given):
            self.send_response(303)
            self.send_header("Set-Cookie", f"tempro={STATE['chave']}; Path=/; "
                             "Max-Age=31536000; HttpOnly; SameSite=Lax")
            self.send_header("Location", "/")
            self.send_header("Content-Length", "0")
            return self.end_headers()
        if path not in ("/manifest.webmanifest", "/icon.svg", "/sw.js") and not self.allowed():
            return self.send_body(LOCKED, "text/html; charset=utf-8", 403)
        if path == "/":
            return self.send_body(PAGE, "text/html; charset=utf-8")
        if path == "/manifest.webmanifest":
            return self.send_body(json.dumps({"name":"TEMpro","short_name":"TEMpro",
                "start_url":"/","display":"standalone","background_color":"#111111",
                "theme_color":"#111111","icons":[{"src":"/icon.svg","sizes":"any",
                "type":"image/svg+xml"}]}), "application/manifest+json")
        if path == "/icon.svg":
            return self.send_body('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
                '<rect width="100" height="100" rx="20" fill="#111"/>'
                '<circle cx="50" cy="50" r="30" fill="none" stroke="#fff" stroke-width="7"/>'
                '<path d="M50 32v20l14 8" stroke="#d33" stroke-width="7" fill="none"/></svg>',
                "image/svg+xml")
        if path == "/sw.js":
            return self.send_body("self.addEventListener('fetch',e=>{e.respondWith(fetch(e.request))});",
                                  "application/javascript")
        if path == "/api/export.csv":
            lines=["cliente;trabalho;horas;recebido;por_hora"]
            for e in STATE["entries"]:
                h=e["seconds"]/3600
                lines.append(f"{e['client']};{e['job']};{h:.2f};{e.get('received',0):.2f};"
                             f"{(e.get('received',0)/h if h else 0):.2f}")
            return self.send_body("\n".join(lines), "text/csv; charset=utf-8")
        if path == "/api/invoice":
            lines=["TEMpro invoice", ""]
            total=0
            for c in report(STATE):
                lines.append(f"{c['client']}: {c['hours']}h x R$ {c['per_hour']:.2f} = R$ {c['received']:.2f}")
                total+=c['received']
            lines += ["", f"Total: R$ {total:.2f}"]
            return self.send_body("\n".join(lines), "text/plain; charset=utf-8")
        if path == "/api/month":
            import datetime
            now=datetime.datetime.now(); cur=prev=0.0
            for e in STATE["entries"]:
                d=datetime.datetime.fromtimestamp(e.get("at",0))
                if (d.year,d.month)==(now.year,now.month): cur+=e.get("received",0)
                elif (d.year*12+d.month)==(now.year*12+now.month-1): prev+=e.get("received",0)
            return self.send_body({"month":round(cur,2),"previous":round(prev,2)})
        if path == "/api/entries":
            return self.send_body(STATE["entries"])
        if path == "/api/report":
            return self.send_body(report(STATE))
        return self.send_body({"erro": "não encontrado"})

    def do_POST(self):
        path = urlparse(self.path).path
        # JSON obrigatorio: outro site aberto no navegador nao consegue mandar pedidos.
        if (not self.allowed() or self.headers.get_content_type() != "application/json"):
            self.close_connection = True
            return self.send_body({"erro": "sem acesso"}, status=403)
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
            elif path == "/api/delete":
                STATE["entries"]=[e for e in STATE["entries"] if e["id"]!=data.get("id")]
            elif path == "/api/target":
                STATE["target"] = float(data.get("target", 100))
            save(STATE)
        return self.send_body({"ok": True, "report": report(STATE)})


if __name__ == "__main__":
    save(STATE)
    print(f"Price of Your Time: http://localhost:{PORT}")
    ip = lan_address()
    if ip:
        print(f"Phone / Celular: http://{ip}:{PORT}/?chave={STATE['chave']}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
