# Cliente HTTP SEM criptografia: manda um GET para o servidor e mostra a resposta
# Uso: python cliente_http.py [ip_do_servidor]

import socket, sys

HOST = "127.0.0.1"
PORTA = 8080

if len(sys.argv) > 1:
    HOST = sys.argv[1]

with socket.create_connection((HOST, PORTA), timeout=5) as sock:
    requisicao = f"GET / HTTP/1.1\r\nHost: {HOST}\r\nConnection: close\r\n\r\n"
    sock.sendall(requisicao.encode("utf-8"))

    # Lê até o servidor fechar a conexão
    resposta = b""
    while True:
        bloco = sock.recv(4096)
        if not bloco:
            break
        resposta += bloco

print(resposta.decode("utf-8"))
