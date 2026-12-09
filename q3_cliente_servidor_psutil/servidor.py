# Servidor TCP que responde informações do sistema (psutil) no formato JSON

import socket, json, time
from struct import pack, unpack
import psutil

HOST = "127.0.0.1"
PORTA = 9600

def bytes_para_gb(valor):
    return round(valor / 1024**3, 2)

# ---------- Uma função para cada opção do menu ----------

def info_cpus():
    frequencia = psutil.cpu_freq()
    return {
        "nucleos_fisicos": psutil.cpu_count(logical=False),
        "nucleos_logicos": psutil.cpu_count(logical=True),
        "frequencia_mhz": round(frequencia.current) if frequencia else None,
        "uso_total_percent": psutil.cpu_percent(interval=1),
        "uso_por_cpu_percent": psutil.cpu_percent(interval=1, percpu=True),
    }

def info_memoria():
    ram = psutil.virtual_memory()
    swap = psutil.swap_memory()
    return {
        "ram": {"total_gb": bytes_para_gb(ram.total), "usada_gb": bytes_para_gb(ram.used),
                "disponivel_gb": bytes_para_gb(ram.available), "uso_percent": ram.percent},
        "virtual_swap": {"total_gb": bytes_para_gb(swap.total), "usada_gb": bytes_para_gb(swap.used),
                         "uso_percent": swap.percent},
    }

def info_discos():
    discos = []
    for particao in psutil.disk_partitions():
        try:
            uso = psutil.disk_usage(particao.mountpoint)
        except PermissionError:
            continue
        discos.append({"dispositivo": particao.device, "montagem": particao.mountpoint,
                       "tipo": particao.fstype, "total_gb": bytes_para_gb(uso.total),
                       "usado_gb": bytes_para_gb(uso.used), "uso_percent": uso.percent})
    return {"particoes": discos}

def info_processos():
    processos = []
    for proc in psutil.process_iter(["pid", "name", "username", "status"]):
        processos.append(proc.info)
    return {"total": len(processos), "processos": processos}

def info_top5_cpu():
    # O primeiro cpu_percent() de cada processo sempre devolve 0, então mede duas vezes com 1 s de intervalo
    processos = list(psutil.process_iter(["pid", "name"]))
    for proc in processos:
        try:
            proc.cpu_percent(None)
        except psutil.NoSuchProcess:
            pass
    time.sleep(1)
    lista = []
    for proc in processos:
        try:
            lista.append({"pid": proc.info["pid"], "nome": proc.info["name"],
                          "cpu_percent": proc.cpu_percent(None)})
        except psutil.NoSuchProcess:
            pass
    lista.sort(key=lambda p: p["cpu_percent"], reverse=True)
    return {"top5": lista[:5]}

def info_redes():
    interfaces = []
    enderecos = psutil.net_if_addrs()
    estados = psutil.net_if_stats()
    contadores = psutil.net_io_counters(pernic=True)
    for nome in enderecos:
        ipv4 = [e.address for e in enderecos[nome] if e.family == socket.AF_INET]
        interfaces.append({"interface": nome, "ipv4": ipv4,
                           "ativa": estados[nome].isup if nome in estados else None,
                           "mb_enviados": round(contadores[nome].bytes_sent / 1024**2, 2) if nome in contadores else None,
                           "mb_recebidos": round(contadores[nome].bytes_recv / 1024**2, 2) if nome in contadores else None})
    return {"interfaces": interfaces}

# Opção escolhida: conexões TCP abertas no servidor (inclui a conexão do próprio cliente)
def info_conexoes():
    conexoes = []
    for c in psutil.net_connections(kind="tcp"):
        # laddr = endereço local (IP, porta); raddr = endereço remoto, vazio quando a porta só está ouvindo
        remoto = f"{c.raddr.ip}:{c.raddr.port}" if c.raddr else "-"
        conexoes.append({"local": f"{c.laddr.ip}:{c.laddr.port}", "remoto": remoto,
                         "status": c.status, "pid": c.pid})
    return {"total": len(conexoes), "conexoes": conexoes}

# ---------- Envio e recebimento com framing (4 bytes de tamanho + JSON) ----------
# A lista de processos passa de 4 KB, então um recv() só não garante a mensagem inteira

# Lê exatamente 'tamanho' bytes (o recv pode devolver menos do que foi pedido)
def receber_exato(conn, tamanho):
    dados = b""
    while len(dados) < tamanho:
        bloco = conn.recv(tamanho - len(dados))
        if not bloco:
            return None
        dados += bloco
    return dados

def receber_json(conn):
    cabecalho = receber_exato(conn, 4)
    if cabecalho is None:
        return None
    tamanho = unpack("!I", cabecalho)[0]
    return json.loads(receber_exato(conn, tamanho).decode("utf-8"))

def enviar_json(conn, mensagem):
    dados = json.dumps(mensagem, ensure_ascii=False).encode("utf-8")
    conn.sendall(pack("!I", len(dados)) + dados)

# Desvia a opção recebida para a função correspondente
def processar(requisicao):
    match requisicao.get("opcao"):
        case "1":
            dados = info_cpus()
        case "2":
            dados = info_memoria()
        case "3":
            dados = info_discos()
        case "4":
            dados = info_processos()
        case "5":
            dados = info_top5_cpu()
        case "6":
            dados = info_redes()
        case "7":
            dados = info_conexoes()
        case _:
            return {"status": "erro", "motivo": "Opcao invalida"}
    return {"status": "ok", "dados": dados}

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as servidor:
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORTA))
    servidor.listen(1)
    print(f"Servidor aguardando em {HOST}:{PORTA}...")
    while True:
        conn, addr = servidor.accept()
        with conn:
            print(f"Conectado com {addr}")
            while True:
                requisicao = receber_json(conn)
                # None = cliente fechou a conexão (opção 8 - Sair)
                if requisicao is None:
                    break
                print(f"Requisição de {addr}: {requisicao}")
                enviar_json(conn, processar(requisicao))
            print(f"Cliente {addr} desconectou")
