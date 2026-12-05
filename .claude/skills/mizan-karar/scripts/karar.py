#!/usr/bin/env python3
"""Mizan-27B Türk hukuku karar modeli istemcisi (yalnız standart kütüphane).

Hugging Face Space'teki Gradio `/karar` ucunu çağırır: olay metni + (isteğe bağlı) tipli sorular
-> soru başına kalibre olasılık (JSON). Model metin üretmez.

Kullanım:
  python3 karar.py "Olay metni..."                       # soru bankasındaki 6 soru
  python3 karar.py -f olay.txt                           # olay metni dosyadan
  python3 karar.py -f olay.txt -q sorular.json           # özel sorular (JSON dosyası)
  python3 karar.py "..." --questions '{"x":{"type":"noul","instructions":"..."}}'
  python3 karar.py "..." --raw                           # ham DecisionResponse JSON

Ortam: HF_TOKEN (isteğe bağlı; ZeroGPU kotası hesabınızdan düşer, girişsiz kota çok düşük).
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request

BASE = os.environ.get(
    "MIZAN_URL", "https://alicankiraz0-mizan-27b-turkish-legal-decision-model.hf.space"
).rstrip("/")
TIMEOUT = int(os.environ.get("MIZAN_TIMEOUT", "600"))  # soğuk GPU 30-60 sn + kuyruk


def _headers(extra=None):
    h = {"User-Agent": "mizan-karar-skill/1.0"}
    tok = os.environ.get("HF_TOKEN")
    if tok:
        h["Authorization"] = f"Bearer {tok}"
    if extra:
        h.update(extra)
    return h


def call_karar(state: str, questions_json: str = "") -> dict:
    body = json.dumps({"data": [state, questions_json]}).encode()
    req = urllib.request.Request(
        f"{BASE}/gradio_api/call/karar", data=body,
        headers=_headers({"Content-Type": "application/json"}), method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        event_id = json.load(r)["event_id"]

    req = urllib.request.Request(f"{BASE}/gradio_api/call/karar/{event_id}", headers=_headers())
    event = None
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:  # SSE akışı
        for raw in r:
            line = raw.decode("utf-8", "replace").rstrip("\n")
            if line.startswith("event:"):
                event = line[6:].strip()
            elif line.startswith("data:"):
                payload = line[5:].strip()
                if event == "complete":
                    data = json.loads(payload)
                    return data[0] if isinstance(data, list) else data
                if event == "error":
                    try:
                        err = json.loads(payload)
                        msg = f"{err.get('title') or 'Hata'}: {err.get('error')}" if isinstance(err, dict) else str(err)
                    except (ValueError, TypeError):
                        msg = payload
                    raise RuntimeError(f"Space hata döndürdü — {msg}")
    raise RuntimeError("Akış sonuç vermeden kapandı (kuyruk/kota sorunu olabilir).")


def summarize(resp: dict) -> str:
    out = []
    for name, a in (resp.get("answers") or {}).items():
        t = a.get("type")
        val = a.get("choice") if t == "choice" else a.get("noul") if t == "noul" else a.get("score")
        conf = a.get("confidence")
        probs = a.get("probabilities") or {}
        top = sorted(probs.items(), key=lambda kv: kv[1], reverse=True)[:3]
        tops = ", ".join(f"{k} {v:.0%}" for k, v in top) if top and isinstance(top[0][1], (int, float)) else ""
        c = f"{conf:.0%}" if isinstance(conf, (int, float)) else conf
        out.append(f"- {name} [{t}]: {val}  (güven {c})" + (f"  | ilk 3: {tops}" if tops else ""))
    meta = {k: resp.get(k) for k in ("model", "latency_ms") if k in resp}
    if meta:
        out.append(f"\n{json.dumps(meta, ensure_ascii=False)}")
    return "\n".join(out) or json.dumps(resp, ensure_ascii=False, indent=2)


def main():
    p = argparse.ArgumentParser(description="Mizan-27B karar modeli (/karar) istemcisi")
    p.add_argument("state", nargs="?", help="Olay metni (en çok 20.000 karakter)")
    p.add_argument("-f", "--file", help="Olay metnini dosyadan oku")
    p.add_argument("-q", "--questions-file", help="Özel sorular JSON dosyası")
    p.add_argument("--questions", default="", help="Özel sorular JSON metni")
    p.add_argument("--raw", action="store_true", help="Ham JSON yazdır")
    a = p.parse_args()

    state = open(a.file, encoding="utf-8").read() if a.file else a.state
    if not state or not state.strip():
        p.error("Olay metni gerekli (argüman ya da -f).")
    q = open(a.questions_file, encoding="utf-8").read() if a.questions_file else a.questions
    if q.strip():
        json.loads(q)  # erken doğrulama

    try:
        resp = call_karar(state.strip(), q.strip())
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}")
    except RuntimeError as e:
        sys.exit(str(e))
    except urllib.error.URLError as e:
        sys.exit(f"Bağlantı hatası: {e.reason} (ağ politikası {BASE} adresini engelliyor olabilir)")
    print(json.dumps(resp, ensure_ascii=False, indent=2) if a.raw else summarize(resp))


if __name__ == "__main__":
    main()
