

from http.server import HTTPServer, CGIHTTPRequestHandler

server_addr = ('192.168.2.105', 80)
server_obj = HTTPServer(server_addr, CGIHTTPRequestHandler)
server_obj.serve_forever()
print('启动')
