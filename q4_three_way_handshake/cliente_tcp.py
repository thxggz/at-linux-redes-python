# Cliente TCP simples: conecta no servidor (aqui acontece o three-way handshake) e envia uma mensagem
# Uso: python3 cliente_tcp.py [ip_do_servidor]

import socket, sys

HOST = "127.0.0.1"
PORTA = 9000

if len(sys.argv) > 1:
    HOST = sys.argv[1]

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    cliente.connect((HOST, PORTA))
    print(f"Conectado em {HOST}:{PORTA}")
    cliente.sendall(b"Ola servidor!")
    print(cliente.recv(1024).decode("utf-8"))
