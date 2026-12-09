'''
Sniffer com Scapy que mostra o conteúdo dos pacotes trocados entre o cliente e o servidor

1. Execute o servidor (servidor_http.py ou servidor_https.py)
2. Execute o sniffer: sudo ../venv/bin/python sniffer_http.py <interface> <porta>
   ex: sudo ../venv/bin/python sniffer_http.py eth0 8080   (HTTP)
       sudo ../venv/bin/python sniffer_http.py eth0 4443   (HTTPS)
3. Execute o cliente
'''

import sys
from scapy.all import sniff, IP, TCP, Raw

INTERFACE = "lo"
PORTA = 8080

if len(sys.argv) > 2:
    INTERFACE = sys.argv[1]
    PORTA = int(sys.argv[2])

def analisar_pacote(pkt):
    # Só interessam os pacotes que levam dados da aplicação (camada Raw)
    if pkt.haslayer(Raw):
        dados = pkt[Raw].load
        # Converte para texto e troca o que não é imprimível por "."
        texto = dados.decode("utf-8", errors="replace")
        texto = "".join(c if c.isprintable() else "." for c in texto)

        print(f"[{pkt[IP].src}:{pkt[TCP].sport} -> {pkt[IP].dst}:{pkt[TCP].dport}] {len(dados)} bytes")
        print("   ", texto[:150])
        if "turma" in texto:
            print("    >>> A mensagem do servidor aparece em texto puro!")

print(f"Capturando na interface '{INTERFACE}' (porta {PORTA}) por 20 segundos...")
sniff(iface=INTERFACE, filter=f"tcp port {PORTA}", timeout=20, prn=analisar_pacote)
print("Captura finalizada")
