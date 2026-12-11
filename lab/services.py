"""Two deliberately weak services, and their hardened versions.

Run only on a machine you own. Nothing here touches other systems.
  python3 lab/services.py weak     # exposes problems
  python3 lab/services.py hardened # same app, fixed
"""
import http.server
import os
import socketserver
import sys
import threading

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "www")
HOST_ALL, HOST_LOCAL = "0.0.0.0", "127.0.0.1"


class ListingHandler(http.server.SimpleHTTPRequestHandler):
    """Weak: serves the whole www folder, with directory listings."""
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=ROOT, **kw)

    def log_message(self, *a):
        pass


class PublicOnlyHandler(ListingHandler):
    """Hardened: only files under www/public, no directory listings, no version banner."""
    server_version, sys_version = "web", ""

    def __init__(self, *a, **kw):
        http.server.SimpleHTTPRequestHandler.__init__(self, *a, directory=os.path.join(ROOT, "public"), **kw)

    def list_directory(self, path):
        self.send_error(404)
        return None


class AdminConsole(socketserver.StreamRequestHandler):
    """A debug console with no password (the classic forgotten service)."""
    def handle(self):
        self.wfile.write(b"DEBUG ADMIN CONSOLE v0.1 - no auth required\n> ")


class Server(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


def run(mode):
    servers = []
    if mode == "weak":
        servers.append(Server((HOST_ALL, 8080), ListingHandler))
        servers.append(Server((HOST_ALL, 9000), AdminConsole))     # open to the network
    else:
        servers.append(Server((HOST_ALL, 8080), PublicOnlyHandler))
        servers.append(Server((HOST_LOCAL, 9000), AdminConsole))   # local only
    for s in servers:
        threading.Thread(target=s.serve_forever, daemon=True).start()
    return servers


if __name__ == "__main__":
    run(sys.argv[1])
    print(f"{sys.argv[1]} services running; Ctrl+C to stop", flush=True)
    threading.Event().wait()
