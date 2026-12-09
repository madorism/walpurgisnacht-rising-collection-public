"""Serve the repository reader on this computer."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

import yaml

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    "/": ("index.html", "text/html"),
    "/index.html": ("index.html", "text/html"),
    "/reader.css": ("reader.css", "text/css"),
    "/reader.js": ("reader.js", "text/javascript"),
}


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def catalog():
    memberships = {}
    publishers = {}
    for folder in ("publications", "web"):
        for path in sorted((ROOT / folder).glob("*/metadata.yaml")):
            metadata = read_yaml(path)
            name = metadata.get("title_zh") or metadata["name"]
            publishers[metadata["id"]] = name
            for item in read_yaml(path.with_name("contents.yaml"))["items"]:
                memberships.setdefault(item["record_id"], []).append(name)

    records = []
    for path in sorted((ROOT / "records").glob("*/metadata.yaml")):
        entry = read_yaml(path)
        language = entry.get("source_language")
        source = path.with_name(f"source.{language}.md")
        translation = path.with_name("translation.zh-Hans.md")
        records.append({
            "id": entry["id"], "title": entry["title_zh"],
            "originalTitle": entry["title_original"], "type": entry["type"],
            "people": [person["name"] for person in entry["participants"]],
            "publishers": memberships.get(entry["id"], []),
            "date": entry["published_at"], "byline": entry["byline"],
            "language": language, "status": entry["status"],
            "notes": entry["notes"], "translationInfo": entry["translation"],
            "urls": list(dict.fromkeys(url for item in entry["sources"] for url in item["urls"])),
            "source": source.read_text(encoding="utf-8") if source.is_file() else "",
            "translation": translation.read_text(encoding="utf-8") if translation.is_file() else "",
        })

    leads = []
    for entry in read_yaml(ROOT / "research" / "leads.yaml")["leads"]:
        hint = entry.get("participants_hint") or {}
        source_ids = (entry.get("publication_id"), entry.get("web_id"))
        leads.append({
            "id": entry["id"], "title": entry["title"], "type": "lead",
            "people": [], "peopleHint": hint.get("text"),
            "publishers": [publishers[item] for item in source_ids if item in publishers],
            "notes": [entry["next_step"]], "urls": entry["source_urls"],
        })
    return {"records": records, "leads": leads}


class Reader(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        try:
            if path == "/api/catalog":
                data = json.dumps(catalog(), ensure_ascii=False, default=str).encode("utf-8")
                content_type = "application/json"
            elif path in FILES:
                name, content_type = FILES[path]
                data = (ROOT / "reader" / name).read_bytes()
            else:
                self.send_error(404)
                return
        except (OSError, ValueError, KeyError, yaml.YAMLError):
            self.log_error("Unable to read the collection")
            self.send_error(500, "Unable to read the collection")
            return
        self.send_response(200)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Security-Policy", "default-src 'self'; base-uri 'none'; object-src 'none'")
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="启动《瓦尔普吉斯的回天》资料阅览页")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), Reader) as server:
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
