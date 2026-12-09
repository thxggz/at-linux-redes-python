# Port scanner multiprocessos: os IPs da subrede são divididos entre os processos do Pool

import socket, subprocess, time
from multiprocessing import Pool

# Os IPs testados vão de 192.168.0.1 até 192.168.0.254 (rede da minha casa)
SUBREDE = "192.168.0."
# Quantidade de processos trabalhando ao mesmo tempo
NUM_PROCESSOS = 64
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

# Função executada pelos processos: devolve (ip, portas) ou None se o host estiver inativo
# Processos não compartilham memória, por isso o resultado volta pelo return e não por uma lista
def verificar_ip(ip):
    if host_ativo(ip):
        return (ip, portas_abertas(ip))
    return None

# O if __name__ evita que cada processo filho execute o programa principal de novo
if __name__ == "__main__":
    inicio = time.perf_counter()

    # pool.map distribui a lista de IPs entre os processos e junta as respostas numa lista
    ips = [SUBREDE + str(i) for i in range(1, 255)]
    with Pool(NUM_PROCESSOS) as pool:
        respostas = pool.map(verificar_ip, ips)

    # Remove os hosts inativos (None); o map já devolve na mesma ordem dos IPs
    resultados = [r for r in respostas if r is not None]

    fim = time.perf_counter()

    # Exibe só os hosts ativos, as portas abertas de cada um e o tempo total
    print(f"Hosts ativos em {SUBREDE}0/24: {len(resultados)}")
    for ip, abertas in resultados:
        portas = ", ".join(f"{p} ({PORTAS[p]})" for p in abertas) or "nenhuma das portas verificadas"
        print(f"  {ip} -> {portas}")
    print(f"Tempo total: {fim - inicio:.2f} s")
