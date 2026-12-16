"""MARUTA 業務ハブ（ローカル版）

使い方:  python hub.py   → Chrome（既定のブラウザ）で http://127.0.0.1:8765 が開きます。
データは同じフォルダの data.json に保存され、保存のたびに backup/ へ控えを残します。
外部ライブラリは不要（Python 3.9 以上の標準ライブラリのみ）。
"""
import json
import shutil
import sys
import threading
import webbrowser
from datetime import datetime
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BASE = Path(__file__).resolve().parent
DATA = BASE / "data.json"
SEED = BASE / "seed.json"
BACKUP = BASE / "backup"
STATIC = BASE / "static"
PORT = 8765
KEEP_BACKUPS = 30
lock = threading.Lock()
EMPTY = {"areas": ["製造・工場", "出荷・ネット注文", "経理・帳票", "カフェ", "人・育成", "商品開発", "設備・総務", "仕組み・AI"], "tasks": [], "autos": [], "links": []}


def load():
    if not DATA.exists():
        if SEED.exists():
            shutil.copy(SEED, DATA)
        else:
            save(EMPTY)
    return json.loads(DATA.read_text(encoding="utf-8"))


def save(obj):
    with lock:
        BACKUP.mkdir(exist_ok=True)
        if DATA.exists():
            stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            shutil.copy(DATA, BACKUP / f"data-{stamp}.json")
            olds = sorted(BACKUP.glob("data-*.json"))
            for f in olds[:-KEEP_BACKUPS]:
                f.unlink()
        tmp = DATA.with_suffix(".tmp")
        tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(DATA)


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *a, **k):
        super().__init__(*a, directory=str(STATIC), **k)

    def log_message(self, *a):
        pass

    def _json(self, code, obj):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith("/api/data"):
            return self._json(200, load())
        return super().do_GET()

    def do_POST(self):
        if not self.path.startswith("/api/data"):
            return self._json(404, {"error": "not found"})
        try:
            n = int(self.headers.get("Content-Length", 0))
            obj = json.loads(self.rfile.read(n).decode("utf-8"))
            if not isinstance(obj, dict) or "tasks" not in obj:
                raise ValueError("形式が正しくありません")
            save(obj)
            return self._json(200, {"ok": True})
        except Exception as e:  # noqa: BLE001
            return self._json(400, {"error": str(e)})


def main():
    srv = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    url = f"http://127.0.0.1:{PORT}/"
    print(f"業務ハブを起動しました → {url}")
    print("終了するときは、この画面で Ctrl+C を押してください。")
    if "--no-browser" not in sys.argv:
        threading.Timer(0.8, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\n終了しました。")


if __name__ == "__main__":
    main()
