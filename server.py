"""Minimal standard-library HTTP API for the Beep job-feed task.

Run from the project root with: python server.py
"""
import json
import os
from pathlib import Path
from urllib.parse import parse_qs
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

JOBS = load(Path(__file__).resolve().parent / "data" / "jobs.json")


def app(environ, start_response):
    if environ.get("REQUEST_METHOD") != "GET" or environ.get("PATH_INFO") != "/jobs":
        body = json.dumps({"error": "Not found"}).encode("utf-8")
        start_response("404 Not Found", [("Content-Type", "application/json; charset=utf-8")])
        return [body]

    params = parse_qs(environ.get("QUERY_STRING", ""))
    city = params.get("city", [None])[0]
    query = params.get("q", [None])[0]
    fresher_value = params.get("fresher_only", ["true"])[0].casefold()
    fresher_only = fresher_value not in {"0", "false", "no"}

    results = search(JOBS, city=city, role_contains=query, fresher_only=fresher_only)
    body = json.dumps(results, ensure_ascii=False).encode("utf-8")
    start_response("200 OK", [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
        ("Access-Control-Allow-Origin", "*"),
    ])
    return [body]


if __name__ == "__main__":
    host = os.environ.get("HOST", "127.0.0.1")
    port = int(os.environ.get("PORT", "8000"))
    print(f"Serving job search API at http://{host}:{port}/jobs")
    with make_server(host, port, app) as httpd:
        httpd.serve_forever()
