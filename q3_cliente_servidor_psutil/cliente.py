# Cliente TCP com menu: envia a opção em JSON e exibe a resposta do servidor

import socket, json
from struct import pack, unpack

SERVIDOR = ("127.0.0.1", 9600)

MENU = """
========= MENU =========
1. CPUs
2. Memória RAM e virtual
3. Discos
4. Processos
5. Processos Top 5 CPU
6. Redes
7. Conexões de rede ativas
8. Sair
========================"""

# Lê exatamente 'tamanho' bytes (o recv pode devolver menos do que foi pedido)
def receber_exato(sock, tamanho):
    dados = b""
    while len(dados) < tamanho:
        bloco = sock.recv(tamanho - len(dados))
        if not bloco:
            return None
        dados += bloco
    return dados

# Framing: os 4 primeiros bytes (!I) informam o tamanho do JSON que vem depois
def receber_json(sock):
    tamanho = unpack("!I", receber_exato(sock, 4))[0]
    return json.loads(receber_exato(sock, tamanho).decode("utf-8"))

def enviar_json(sock, mensagem):
    dados = json.dumps(mensagem).encode("utf-8")
    sock.sendall(pack("!I", len(dados)) + dados)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as cliente:
    try:
        cliente.connect(SERVIDOR)
    except ConnectionRefusedError:
        print("Conexão recusada: o servidor não está rodando. Execute o servidor.py primeiro.")
        exit()
    while True:
        print(MENU)
        opcao = input("Escolha uma opção: ").strip()
        if opcao == "8":
            print("Encerrando o cliente.")
            break
        enviar_json(cliente, {"opcao": opcao})
        resposta = receber_json(cliente)
        print(json.dumps(resposta, indent=2, ensure_ascii=False))
