import http.server, os, time, sys
os.chdir(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def copyfile(self, src, dst):
        slow = self.path.endswith('.zip')
        while True:
            b = src.read(8192 if slow else 65536)
            if not b: break
            dst.write(b)
            if slow: time.sleep(0.4)
    def log_message(self, f, *a): sys.stderr.write((f % a) + '\n')
http.server.ThreadingHTTPServer(('0.0.0.0', 8080), H).serve_forever()
