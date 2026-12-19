# SPDX-License-Identifier: GPL-3.0-or-later
"""Private, authenticated subset of the Jami name server protocol."""
import base64
import ctypes as C
import hmac
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
import os
from pathlib import Path
import re
import sqlite3
from urllib.parse import unquote

DB = Path(os.environ["STATE_DIRECTORY"]) / "names.sqlite3"
TOKEN = (Path(os.environ["CREDENTIALS_DIRECTORY"]) / "directory-token").read_bytes().strip()
if not re.fullmatch(rb"[a-f0-9]{64}", TOKEN):
    raise RuntimeError("Directory credential missing or malformed")
VERIFY = C.CDLL(str(Path(__file__).with_name("verify.so"))).verify_mapping
VERIFY.argtypes = (C.c_char_p, C.c_uint, C.c_char_p, C.c_uint, C.c_char_p, C.c_char_p)
VERIFY.restype = C.c_int
NAME = re.compile(r"[a-z0-9-]{3,32}")
ADDRESS = re.compile(r"[a-f0-9]{40}")
DATABASE = sqlite3.connect(DB, timeout=3)
DATABASE.execute("""CREATE TABLE IF NOT EXISTS names(
    name TEXT PRIMARY KEY, addr TEXT UNIQUE NOT NULL,
    publickey TEXT NOT NULL, signature TEXT NOT NULL)""")
DATABASE.row_factory = sqlite3.Row


class Directory(BaseHTTPRequestHandler):
    server_version = "LanQiao"
    sys_version = ""

    def log_message(self, *_args):
        pass  # No access logs, request paths or credentials.

    def reply(self, code, data):
        body = json.dumps(data, separators=(",", ":")).encode("ascii")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def handle_request(self):
        auth = self.headers.get_all("Authorization", [])
        if len(auth) != 1 or not hmac.compare_digest(auth[0].encode("latin1"), b"Bearer " + TOKEN):
            return self.reply(401, {"error": "Unauthorized"})
        route = re.fullmatch(r"/lanqiao/v1/(name|addr)/([^/?]+)", self.path)
        if not route:
            return self.reply(400, {"error": "Invalid request"})
        field, raw = route.groups()
        item = unquote(raw).lower()
        if not (NAME if field == "name" else ADDRESS).fullmatch(item):
            return self.reply(400, {"error": "Invalid identifier"})
        if self.command == "GET":
            query = "SELECT * FROM names WHERE name=?" if field == "name" else "SELECT * FROM names WHERE addr=?"
            row = DATABASE.execute(query, (item,)).fetchone()
            return self.reply(200, dict(row)) if row else self.reply(404, {"error": "Not found"})
        if field != "name":
            return self.reply(405, {"error": "Unsupported operation"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 16384:
                raise ValueError()
            doc = json.loads(self.rfile.read(length))
            addr = doc["addr"].lower()
            if not ADDRESS.fullmatch(addr):
                raise ValueError()
            key = base64.b64decode(doc["publickey"], validate=True)
            sig = base64.b64decode(doc["signature"], validate=True)
            if not (key.startswith(b"-----BEGIN PUBLIC KEY-----") and len(key) <= 4096 and 0 < len(sig) <= 1024):
                raise ValueError()
        except (KeyError, TypeError, ValueError, AttributeError, RecursionError):
            return self.reply(400, {"error": "Invalid registration"})
        if not VERIFY(key, len(key), sig, len(sig), item.encode("ascii"), bytes.fromhex(addr)):
            return self.reply(401, {"error": "Invalid proof"})
        try:
            with DATABASE:
                DATABASE.execute("INSERT INTO names VALUES(?,?,?,?)",
                                 (item, addr, doc["publickey"], doc["signature"]))
        except sqlite3.IntegrityError:
            if not DATABASE.execute("SELECT 1 FROM names WHERE name=? AND addr=?", (item, addr)).fetchone():
                return self.reply(409, {"error": "Already registered"})
        return self.reply(200, {"success": True})

    def do_GET(self):
        try:
            self.handle_request()
        except sqlite3.Error:
            self.reply(503, {"error": "Temporarily unavailable"})

    do_POST = do_GET

    def setup(self):
        self.request.settimeout(5)
        super().setup()


if __name__ == "__main__":
    HTTPServer(("127.0.0.1", 19141), Directory).serve_forever()
