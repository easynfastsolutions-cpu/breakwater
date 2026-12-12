"""Local research server. Keep the optional CoinGecko key in the server environment."""
import os, json, re, time, threading
from pathlib import Path
from urllib.parse import urlsplit, parse_qs
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

ROOT = Path(__file__).resolve().parent
LOCK = threading.Lock()
CACHE = {}
KEY = os.environ.get("COINGECKO_PRO_API_KEY") or os.environ.get("COINGECKO_DEMO_API_KEY")
PRO = bool(os.environ.get("COINGECKO_PRO_API_KEY"))
BASE = ("https://pro-api.coingecko.com" if PRO else "https://api.coingecko.com") + "/api/v3/onchain/"
GT = "https://api.geckoterminal.com/api/v2/"

def fetch_pool(mint):
    if not re.fullmatch("[1-9A-HJ-NP-Za-km-z]{32,44}", mint):
        raise ValueError("Invalid address")
    with LOCK:
        if mint in CACHE and time.monotonic() < CACHE[mint][0]:
            return CACHE[mint][1]
        url = (BASE if KEY else GT) + "networks/solana/tokens/" + mint + "/pools?include=base_token,quote_token,dex"
        headers = {"Accept":"application/json"}
        if KEY:
            headers["x-cg-pro-api-key" if PRO else "x-cg-demo-api-key"] = KEY
        with urlopen(Request(url, headers=headers), timeout=18) as response:
            when = response.headers.get("Date")
            date = parsedate_to_datetime(when) if when else datetime.now(timezone.utc)
            data = json.load(response)
        result = dict(payload=data, source=dict(url=url, date=date.isoformat(),
                     provider="CoinGecko Onchain" if KEY else "GeckoTerminal"))
        if len(CACHE) >= 128:
            CACHE.pop(next(iter(CACHE)))
        CACHE[mint] = (time.monotonic()+300, result)
        return result

class App(BaseHTTPRequestHandler):
    def send(self, status, obj):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.end_headers()
            self.wfile.write((ROOT / "index.html").read_bytes().replace(b"<head>", b'<head><meta name="pool-proxy">'))
        elif url.path == "/api/pools":
            try:
                self.send(200,fetch_pool(parse_qs(url.query).get("mint",[""])[0]))
            except HTTPError as exc:
                self.send(exc.code,dict(error="Data provider HTTP "+str(exc.code)))
            except ValueError:
                self.send(400,dict(error="Check mint or provider data"))
            except OSError:
                self.send(502,dict(error="Provider unreachable"))
        else:
            self.send_error(404)

if __name__ == "__main__":
    print("Open http://127.0.0.1:8000/")
    ThreadingHTTPServer(("127.0.0.1",8000),App).serve_forever()
