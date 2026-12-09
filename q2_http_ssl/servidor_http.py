# Servidor HTTP SEM criptografia: tudo trafega em texto puro

from http.server import HTTPServer, BaseHTTPRequestHandler

HOST = "0.0.0.0"
PORTA = 8080

# Herda de BaseHTTPRequestHandler e define o que o servidor responde quando recebe um GET
class MeuHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        mensagem = "Olá turma, conexão HTTP estabelecida!"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(mensagem.encode("utf-8"))

servidor = HTTPServer((HOST, PORTA), MeuHandler)
print(f"Servidor HTTP ouvindo em {HOST}:{PORTA}...")
servidor.serve_forever()
