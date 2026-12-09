# Cliente HTTPS: o mesmo cliente HTTP, mas o socket é envelopado (wrap) com TLS
# O cert.pem do servidor precisa estar na mesma pasta do cliente
# Uso: python cliente_https.py [ip_do_servidor]

import socket, ssl, sys

HOST = "127.0.0.1"
PORTA = 4443
CERTIFICADO = "cert.pem"

if len(sys.argv) > 1:
    HOST = sys.argv[1]

# Contexto TLS que confia no certificado do nosso servidor (ele é autoassinado)
contexto = ssl.create_default_context(cafile=CERTIFICADO)

with socket.create_connection((HOST, PORTA), timeout=5) as sock:
    # Envelopa o socket comum e gera o socket seguro; o server_hostname é conferido com o certificado
    with contexto.wrap_socket(sock, server_hostname=HOST) as ssock:
        certificado = ssock.getpeercert()
        print("Versão do protocolo:", ssock.version())
        print("Cifra negociada:", ssock.cipher())
        print("Certificado emitido para:", certificado["subject"])
        print("Válido até:", certificado["notAfter"])
        print()

        requisicao = f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
        ssock.sendall(requisicao.encode("utf-8"))

        # Lê até o servidor fechar a conexão
        resposta = b""
        while True:
            bloco = ssock.recv(4096)
            if not bloco:
                break
            resposta += bloco

print(resposta.decode("utf-8"))
