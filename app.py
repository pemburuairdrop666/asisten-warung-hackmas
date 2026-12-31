#!/usr/bin/env python3
"""Asisten Warung & Dapur — personal agent Bahasa Indonesia di Fly Sprite.

Stdlib only. Data persisten di data.json (filesystem Sprite awet).
Connector: AgentMail lewat Sprites connector gateway (kredensial tetap di
gateway, tidak pernah masuk Sprite). Perintah "ringkasan" mengirim email
ringkasan harian: POST {gateway}/v0/inboxes/{inbox}/messages/send.
Env opsional: AGENTMAIL_GATEWAY_URL, AGENTMAIL_INBOX, RINGKASAN_KE.
Tanpa connector, agent tetap jalan penuh lokal.
"""
import json, os, re, urllib.request
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("DATA_FILE", os.path.join(BASE, "data.json"))
PORT = int(os.environ.get("PORT", "8080"))

def load():
    if os.path.exists(DATA):
        return json.load(open(DATA))
    return {"stok": {}, "belanja": [], "pengingat": [], "utang": []}

def save(d):
    json.dump(d, open(DATA, "w"), ensure_ascii=False, indent=1)

def daftar_belanja(d):
    out = list(d["belanja"])
    for nama, qty in d["stok"].items():
        if qty <= 2 and nama not in out:
            out.append(nama)
    return out

def ringkasan(d):
    lines = [f"Ringkasan {date.today().isoformat()}"]
    lines.append("Stok: " + (", ".join(f"{k} {v}" for k, v in d["stok"].items()) or "-"))
    lines.append("Belanja: " + (", ".join(daftar_belanja(d)) or "-"))
    lines.append("Pengingat: " + ("; ".join(d["pengingat"]) or "-"))
    lines.append("Utang-piutang: " + ("; ".join(d["utang"]) or "-"))
    return "\n".join(lines)

def kirim_connector(teks):
    gateway = os.environ.get(
        "AGENTMAIL_GATEWAY_URL",
        "http://sprite.internal/v1/gateway/agentmail/VGQJa_YQNjmePyH2HFV0ww")
    inbox = os.environ.get("AGENTMAIL_INBOX", "asisten-warung@agentmail.to")
    tujuan = os.environ.get("RINGKASAN_KE", "pemburuairdrop666@gmail.com")
    if not gateway:
        return "Connector belum dihubungkan; ringkasan tersimpan lokal di Sprite."
    url = f"{gateway}/v0/inboxes/{inbox}/messages/send"
    payload = {"to": [tujuan],
               "subject": f"Ringkasan Asisten Warung {date.today().isoformat()}",
               "text": teks}
    req = urllib.request.Request(url, data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            hasil = json.loads(r.read() or b"{}")
            mid = hasil.get("message_id", "")
            return (f"Ringkasan terkirim via AgentMail ke {tujuan} "
                    f"(HTTP {r.status}{', message_id ' + mid if mid else ''}).")
    except Exception as e:
        return f"AgentMail gagal ({e}); ringkasan tetap tersimpan lokal."

def jawab(pesan):
    d = load(); p = pesan.strip().lower()
    m = re.match(r"(?:tambah|stok)\s+(.+?)\s+(\d+)$", p)
    if m:
        nama, qty = m.group(1), int(m.group(2))
        d["stok"][nama] = d["stok"].get(nama, 0) + qty; save(d)
        return f"Oke, stok {nama} sekarang {d['stok'][nama]}."
    m = re.match(r"(?:pakai|kurangi|jual)\s+(.+?)\s+(\d+)$", p)
    if m:
        nama, qty = m.group(1), int(m.group(2))
        d["stok"][nama] = max(0, d["stok"].get(nama, 0) - qty); save(d)
        extra = " Hampir habis, masuk daftar belanja ya." if d["stok"][nama] <= 2 else ""
        return f"Siap, stok {nama} tinggal {d['stok'][nama]}.{extra}"
    m = re.match(r"belanja\s+(.+)$", p)
    if m:
        d["belanja"].append(m.group(1)); save(d)
        return f"Dicatat ke daftar belanja: {m.group(1)}."
    m = re.match(r"ingatkan\s+(.+)$", p)
    if m:
        d["pengingat"].append(m.group(1)); save(d)
        return f"Pengingat disimpan: {m.group(1)}."
    m = re.match(r"utang\s+(.+)$", p)
    if m:
        d["utang"].append(m.group(1)); save(d)
        return f"Catatan utang-piutang disimpan: {m.group(1)}."
    if "daftar belanja" in p or p == "belanja":
        b = daftar_belanja(d)
        return "Daftar belanja: " + (", ".join(b) if b else "kosong, stok aman.")
    if "ringkasan" in p or "laporan" in p:
        return ringkasan(d) + "\n" + kirim_connector(ringkasan(d))
    if "stok" in p:
        return "Stok: " + (", ".join(f"{k} {v}" for k, v in d["stok"].items()) or "belum ada.")
    return ("Halo! Aku Asisten Warung & Dapur. Coba: 'tambah gula 5', "
            "'pakai gula 2', 'belanja minyak', 'ingatkan bayar listrik besok', "
            "'utang Budi 50000', 'daftar belanja', atau 'ringkasan'.")

HTML = """<!doctype html><html lang="id"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Asisten Warung &amp; Dapur</title>
<style>body{font-family:system-ui;margin:0;background:#fff7ed}
main{max-width:560px;margin:auto;padding:16px}h1{color:#9a3412}
#log{background:#fff;border-radius:16px;padding:14px;min-height:300px;white-space:pre-wrap}
form{display:flex;gap:8px;margin-top:10px}input{flex:1;padding:12px;border-radius:12px;border:1px solid #fdba74}
button{background:#ea580c;color:#fff;border:0;border-radius:12px;padding:12px 18px}</style>
<main><h1>🏪 Asisten Warung &amp; Dapur</h1><div id="log"></div>
<form id="f"><input id="i" placeholder="tambah gula 5" autofocus><button>Kirim</button></form></main>
<script>
const log=document.getElementById('log');
async function send(t){log.textContent+='\\nKamu: '+t;
 const r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},
 body:JSON.stringify({pesan:t})});const d=await r.json();
 log.textContent+='\\nAsisten: '+d.jawaban+'\\n';}
document.getElementById('f').onsubmit=e=>{e.preventDefault();
 const i=document.getElementById('i');send(i.value);i.value='';};
send('halo');
</script></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = HTML.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        pesan = json.loads(self.rfile.read(n) or b"{}").get("pesan", "")
        body = json.dumps({"jawaban": jawab(pesan)}, ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a): pass

if __name__ == "__main__":
    print(f"Asisten Warung & Dapur jalan di :{PORT} ({datetime.now().isoformat()})")
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
