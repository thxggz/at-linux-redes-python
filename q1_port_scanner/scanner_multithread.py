# Port scanner multithread: cada IP da subrede é verificado por uma thread

import socket, subprocess, time, threading

# Os IPs testados vão de 192.168.0.1 até 192.168.0.254 (rede da minha casa)
SUBREDE = "192.168.0."
# Porta -> serviço. O enunciado cita 56 para o DNS, mas a porta padrão do DNS é a 53
PORTAS = {20: "FTP", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP",
          53: "DNS", 80: "HTTP", 110: "POP", 443: "HTTPS"}

# Executa o comando ping do Linux: -c 1 = manda só 1 pacote, -W 1 = espera no máximo 1 segundo
# A saída do ping é descartada (DEVNULL); só interessa o código de retorno: 0 = o host respondeu
def host_ativo(ip):
    retorno = subprocess.run(["ping", "-c", "1", "-W", "1", ip],
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return retorno.returncode == 0

# Para cada porta, tenta abrir uma conexão TCP com o host
# connect_ex devolve 0 quando a conexão funciona (porta aberta) e um código de erro quando não
# O timeout de 0,5 s evita ficar travado esperando uma porta que não responde
def portas_abertas(ip):
    abertas = []
    for porta in PORTAS:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(0.5)
            if sock.connect_ex((ip, porta)) == 0:
                abertas.append(porta)
    return abertas

# Função executada por cada thread: se o host estiver ativo, guarda o resultado na lista
# A lista é a mesma para todas as threads (memória compartilhada)
def verificar_ip(ip, resultados):
    if host_ativo(ip):
        resultados.append((ip, portas_abertas(ip)))

inicio = time.perf_counter()

# Cria e inicia uma thread para cada IP: todas ficam esperando o ping ao mesmo tempo
resultados = []
threads = []
for i in range(1, 255):
    ip = SUBREDE + str(i)
    t = threading.Thread(target=verificar_ip, args=(ip, resultados))
    t.start()
    threads.append(t)

# Espera todas as threads terminarem antes de medir o tempo
for t in threads:
    t.join()

fim = time.perf_counter()

# As threads terminam fora de ordem, então ordena pelo último número do IP
resultados.sort(key=lambda item: int(item[0].split(".")[-1]))

# Exibe só os hosts ativos, as portas abertas de cada um e o tempo total
print(f"Hosts ativos em {SUBREDE}0/24: {len(resultados)}")
for ip, abertas in resultados:
    portas = ", ".join(f"{p} ({PORTAS[p]})" for p in abertas) or "nenhuma das portas verificadas"
    print(f"  {ip} -> {portas}")
print(f"Tempo total: {fim - inicio:.2f} s")
