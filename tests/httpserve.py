"""本機靜態伺服器（只綁定 127.0.0.1）。測試與 Fixture 產生都用它開頁面，而不用 file://：
file:// 下 Chromium 換頁或 reload 時，偶爾讀不到剛寫入的 localStorage，會讓測試不穩定。"""
import functools, http.server, pathlib, threading

ROOT = pathlib.Path(__file__).resolve().parent.parent

class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass

class Server:
    def __init__(self, root=ROOT):
        self.root = pathlib.Path(root).resolve()
        h = functools.partial(_Quiet, directory=str(self.root))
        self.httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
        self.port = self.httpd.server_address[1]
        self.t = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.t.start()
    def url(self, path):
        p = pathlib.Path(path).resolve()
        return f"http://127.0.0.1:{self.port}/" + p.relative_to(self.root).as_posix()
    def close(self):
        self.httpd.shutdown()
        self.httpd.server_close()

_server = None
def get():
    global _server
    if _server is None:
        _server = Server()
    return _server
