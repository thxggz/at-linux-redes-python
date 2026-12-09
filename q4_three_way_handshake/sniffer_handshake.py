'''
Sniffer com Scapy que mostra o three-way handshake (SYN, SYN-ACK, ACK) e o MSS anunciado

1. Execute o servidor_tcp.py
2. Execute o sniffer: sudo ./venv/bin/python sniffer_handshake.py [interface]
3. Execute o cliente_tcp.py
'''

import sys
from scapy.all import sniff, IP, TCP

PORTA_SERVIDOR = 9000
INTERFACE = "lo"

if len(sys.argv) > 1:
    INTERFACE = sys.argv[1]

# Guarda o MSS anunciado no SYN (cliente) e no SYN-ACK (servidor)
mss_anunciado = {}
etapas = []

def analisar_pacote(pkt):
    ip = pkt[IP]
    tcp = pkt[TCP]
    flags = str(tcp.flags)
    # As opções do TCP vêm como lista de tuplas, ex: [('MSS', 65495), ('SAckOK', b''), ...]
    opcoes = dict((nome, valor) for nome, valor in tcp.options if isinstance(nome, str))

    # Na interface lo o mesmo pacote aparece duas vezes (saída e entrada),
    # por isso cada etapa só é aceita na ordem certa: SYN -> SYN-ACK -> ACK
    if flags == "S" and len(etapas) == 0:
        etapa = "1/3 SYN      (cliente pede a conexão)"
        mss_anunciado["cliente"] = opcoes.get("MSS")
    elif flags == "SA" and len(etapas) == 1:
        etapa = "2/3 SYN-ACK  (servidor aceita)"
        mss_anunciado["servidor"] = opcoes.get("MSS")
    elif flags == "A" and len(etapas) == 2:
        etapa = "3/3 ACK      (cliente confirma, conexão estabelecida)"
    else:
        return
    etapas.append(flags)

    print(etapa)
    print(f"    {ip.src}:{tcp.sport} -> {ip.dst}:{tcp.dport}")
    print(f"    Flags: {flags} | Seq: {tcp.seq} | Ack: {tcp.ack} | Janela: {tcp.window}")
    if "MSS" in opcoes:
        print(f"    MSS anunciado: {opcoes['MSS']} bytes")
    print(f"    Opções TCP: {tcp.options}")

# Para a captura quando os 3 pacotes do handshake forem vistos
def handshake_completo(pkt):
    return len(etapas) == 3

print(f"Capturando na interface '{INTERFACE}' (porta {PORTA_SERVIDOR}) por até 30 segundos...")
sniff(iface=INTERFACE, filter=f"tcp port {PORTA_SERVIDOR}", timeout=30,
      prn=analisar_pacote, stop_filter=handshake_completo)

if "cliente" in mss_anunciado and "servidor" in mss_anunciado:
    # Cada lado não envia segmentos maiores que o MSS anunciado pelo outro, então vale o menor dos dois
    mss_usado = min(mss_anunciado["cliente"], mss_anunciado["servidor"])
    print(f"\nMSS do cliente: {mss_anunciado['cliente']} | MSS do servidor: {mss_anunciado['servidor']}")
    print(f"MSS usado na troca de dados: {mss_usado} bytes")
else:
    print("Handshake não capturado")
