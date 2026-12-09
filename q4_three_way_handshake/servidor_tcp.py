# Servidor TCP simples: aceita uma conexão, mostra o MSS e devolve a mensagem recebida

import socket

HOST = "0.0.0.0"
PORTA = 9000

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(1)
    print(f"Servidor aguardando em {HOST}:{PORTA}...")
    conn, addr = servidor.accept()
    with conn:
        print(f"Conectado com {addr}")
        # MSS que o sistema operacional definiu para esta conexão
        print("MSS da conexão (TCP_MAXSEG):", conn.getsockopt(socket.IPPROTO_TCP, socket.TCP_MAXSEG), "bytes")
        dados = conn.recv(1024)
        print("Mensagem recebida:", dados.decode("utf-8"))
        conn.sendall(b"Recebido: " + dados)
