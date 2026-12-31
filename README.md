# Asisten Warung & Dapur — Fly Hack-mas 2026

Personal agent Bahasa Indonesia untuk ibu/UMKM, jalan persisten di Fly Sprite.
Ingat stok, daftar belanja otomatis saat stok menipis, pengingat, dan catatan
utang-piutang sederhana. Data awet di filesystem Sprite (`data.json`).

## Jalan
`python3 app.py` lalu buka URL Sprite (port 8080, service `http`).

## Connector (syarat Hack-mas: minimal 1)
AgentMail terhubung lewat Sprites Connectors (kredensial di gateway, tidak
masuk Sprite). Perintah "ringkasan" mengirim email ringkasan harian dari
inbox `asisten-warung@agentmail.to` via
`POST {gateway}/v0/inboxes/{inbox}/messages/send`. Env opsional:
`AGENTMAIL_GATEWAY_URL`, `AGENTMAIL_INBOX`, `RINGKASAN_KE`.
Tanpa connector agent tetap berfungsi penuh lokal.

## Contoh perintah
- `tambah gula 5` / `pakai gula 2`
- `belanja minyak` / `daftar belanja`
- `ingatkan bayar listrik besok`
- `utang Budi 50000`
- `ringkasan`
