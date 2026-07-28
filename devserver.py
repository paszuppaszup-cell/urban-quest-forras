#!/usr/bin/env python3
"""Statikus dev-szerver, ami MINDEN válaszra no-cache fejlécet tesz,
így a böngésző soha nem szolgál ki elavult (cache-elt) fájlt fejlesztés közben.
Többszálú + hibatűrő, hogy a párhuzamos kérések ne akasszák meg."""
import http.server
import socketserver
import os
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5510


class NoCacheHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=DIR, **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-store, no-cache, must-revalidate, max-age=0')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')
        super().end_headers()

    # a kliens szakadozó kapcsolata ne dobjon fel csúnya stacktrace-t / ne álljon meg
    def handle_one_request(self):
        try:
            super().handle_one_request()
        except (ConnectionResetError, ConnectionAbortedError, BrokenPipeError):
            self.close_connection = True

    def log_message(self, *args):
        pass  # csendes


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == '__main__':
    with Server(("", PORT), NoCacheHandler) as httpd:
        print(f"Urban Quest dev-szerver (no-cache, threaded): http://localhost:{PORT}  —  {DIR}")
        httpd.serve_forever()
