from http.server import BaseHTTPRequestHandler
import urllib.parse
import mimetypes
import pathlib
import json
from datetime import datetime
import os
from utils import load_data, save_data
from jinja2 import Environment, FileSystemLoader


STORAGE_DIR = "storage"
DATA_FILE = os.path.join(STORAGE_DIR, "data.json")

PAGES_DIR = pathlib.Path("pages")
STATIC_DIR = pathlib.Path("static")
TEMPLATES_DIR = pathlib.Path("templates")

env = Environment(loader=FileSystemLoader(TEMPLATES_DIR))


class HttpHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)

        if pr_url.path == "/":
            self.send_html_file("index.html")

        elif pr_url.path == "/message":
            self.send_html_file("message.html")

        elif pr_url.path == "/read":
            self.send_template()

        else:
            static_path = STATIC_DIR / pr_url.path.lstrip("/")
            if static_path.exists():
                self.send_static(static_path)
            else:
                self.send_html_file("error.html", 404)

    def do_POST(self):
        content_length = int(self.headers.get("Content-Length", 0))
        if content_length <= 0:
            self.send_error(411, "Length Required")
            return

        body = self.rfile.read(content_length).decode("utf-8")
        parsed = urllib.parse.parse_qs(body)

        username = parsed.get("username", [""])[0]
        message = parsed.get("message", [""])[0]

        timestamp = datetime.now().isoformat(sep=" ")
        entry = {"username": username, "message": message}

        try:
            data = load_data(DATA_FILE)
        except Exception:
            data = {}

        data[timestamp] = entry

        try:
            save_data(DATA_FILE, data)
        except Exception as e:
            print("Failed to save data.json:", e)
            self.send_error(500, "Internal Server Error")
            return

        self.send_response(302)
        self.send_header("Location", "/read")
        self.end_headers()

    def send_html_file(self, filename, status=200):
        file_path = PAGES_DIR / filename
        if not file_path.exists():
            file_path = PAGES_DIR / "error.html"
            status = 404

        self.send_response(status)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()

        with open(file_path, "rb") as fd:
            self.wfile.write(fd.read())

    def send_static(self, static_path: pathlib.Path):
        self.send_response(200)
        mime_type, _ = mimetypes.guess_type(static_path)
        self.send_header("Content-type", mime_type or "text/plain")
        self.end_headers()

        with open(static_path, "rb") as file:
            self.wfile.write(file.read())

    def send_template(self):
        data_file = pathlib.Path(DATA_FILE)
        messages = {}

        if data_file.exists():
            with open(data_file, "r", encoding="utf-8") as f:
                try:
                    messages = json.load(f)
                except json.JSONDecodeError:
                    messages = {}

        template = env.get_template("read.html")
        html = template.render(messages=messages)

        self.send_response(200)
        self.send_header("Content-type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(html.encode("utf-8"))
