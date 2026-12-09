# Executa servidor, sniffer e cliente na mesma máquina (interface lo) e salva a saída em evidencias/
# Uso: sudo bash rodar_q4.sh            -> teste local na interface lo
#      sudo bash rodar_q4.sh eth0 espera -> sniffer na eth0, cliente executado em outra máquina
cd "$(dirname "$0")"
PY="$(cd .. && pwd)/venv/bin/python"
INTERFACE=${1:-lo}
$PY -u servidor_tcp.py > ../evidencias/q4_servidor_$INTERFACE.txt 2>&1 &
$PY -u sniffer_handshake.py $INTERFACE > ../evidencias/q4_sniffer_$INTERFACE.txt 2>&1 &
PID_SNIFFER=$!
sleep 10  # tempo para o Scapy carregar antes do cliente conectar
if [ "$2" != "espera" ]; then
    $PY cliente_tcp.py 127.0.0.1 > ../evidencias/q4_cliente_$INTERFACE.txt 2>&1
fi
wait $PID_SNIFFER
