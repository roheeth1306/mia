import json
import os
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
import config

BASE = os.path.dirname(os.path.abspath(__file__))

# The browser page reads this every 40 ms
STATE = {"emotion": "neutral", "mouth": 0.0}

HTML = ("avatar.html", "text/html; charset=utf-8")
FILES = {
    "/": HTML,
    "/index.html": HTML,
    "/mia.vrm": ("mia.vrm", "application/octet-stream"),
}


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/state":
            body = json.dumps(STATE).encode("utf-8")
            ctype = "application/json"
        elif path in FILES:
            name, ctype = FILES[path]
            full = str(config.AVATAR_FILE) if path == "/mia.vrm" else os.path.join(BASE, name)
            if path == "/mia.vrm" and not os.path.exists(full):
                full = os.path.join(BASE, name)
            if not os.path.exists(full):
                self.send_error(404, name + " not found in " + BASE)
                return
            with open(full, "rb") as f:
                body = f.read()
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def log_message(self, *args):
        pass


def start(open_browser=True, ports=None):
    """Serve the 3D avatar locally. Returns its URL, or None if no port is free."""
    for port in ports or range(8010, 8016):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        except OSError:
            continue
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = "http://localhost:" + str(port)
        print("Mia's body is at", url)
        if open_browser:
            webbrowser.open(url)
        return url
    print("Could not start the avatar server (ports 8010-8015 are busy).")
    return None


def set_emotion(name):
    name = str(name).strip().lower()
    STATE["emotion"] = name if name in {"happy", "shy", "teasing", "sad", "surprised", "annoyed", "neutral"} else "neutral"


def set_mouth(value):
    STATE["mouth"] = float(value)


def envelope(samples, sr, step=0.04):
    """Turn speech audio into a list of mouth-opening values (0 to 1), one per 40 ms."""
    hop = max(1, int(sr * step))
    n = len(samples) // hop
    if n == 0:
        return []
    frames = samples[: n * hop].reshape(n, hop)
    rms = np.sqrt((frames ** 2).mean(axis=1))
    peak = np.percentile(rms, 95) + 1e-6
    return np.clip(rms / peak, 0, 1).tolist()


def feed_mouth(env, stop_event, step=0.04):
    """Move the mouth in time with the audio while it plays."""
    start = time.monotonic()
    while not stop_event.is_set():
        i = int((time.monotonic() - start) / step)
        if i >= len(env):
            break
        set_mouth(env[i])
        time.sleep(0.02)
    set_mouth(0.0)
