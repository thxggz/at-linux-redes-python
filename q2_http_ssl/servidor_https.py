# Servidor HTTPS: o mesmo servidor HTTP, mas o socket é envelopado (wrap) com TLS
# Antes de executar, gere o certificado e a chave com o gerar_certificado.sh

import ssl
from http.server import HTTPServer, BaseHTTPRequestHandler

HOST = "0.0.0.0"
PORTA = 4443  # a porta padrão do HTTPS é a 443; uso a 4443 para não ter conflito
CERTIFICADO = "cert.pem"   # certificado digital do servidor (contém a chave pública)
CHAVE_PRIVADA = "key.pem"  # chave privada do servidor (não sai do servidor)

# Herda de BaseHTTPRequestHandler e define o que o servidor responde quando recebe um GET
class MeuHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        mensagem = "Olá turma, conexão HTTPS estabelecida!"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(mensagem.encode("utf-8"))

servidor = HTTPServer((HOST, PORTA), MeuHandler)

# Contexto TLS com o certificado e a chave privada do servidor
contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
contexto.load_cert_chain(certfile=CERTIFICADO, keyfile=CHAVE_PRIVADA)

# Envelopa o socket do servidor: daqui para frente toda a comunicação é criptografada
servidor.socket = contexto.wrap_socket(servidor.socket, server_side=True)

print(f"Servidor HTTPS ouvindo em {HOST}:{PORTA}...")
servidor.serve_forever()
