# Sobe o servidor e o sniffer na eth0 e espera o cliente (executado no Windows) fazer a requisição
# Uso: sudo bash rodar_q2.sh http     ou     sudo bash rodar_q2.sh https
cd "$(dirname "$0")"
PY="$(cd .. && pwd)/venv/bin/python"
if [ "$1" = "https" ]; then
    SERVIDOR=servidor_https.py; PORTA=4443
else
    SERVIDOR=servidor_http.py; PORTA=8080
fi
$PY -u $SERVIDOR > ../evidencias/q2_servidor_$1.txt 2>&1 &
PID_SERVIDOR=$!
$PY -u sniffer_http.py eth0 $PORTA > ../evidencias/q2_sniffer_$1.txt 2>&1
kill $PID_SERVIDOR
