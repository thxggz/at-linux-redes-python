# Executa as três versões do port scanner e salva a saída em evidencias/
cd "$(dirname "$0")"
for versao in monothread multithread multiprocessos; do
    echo "===== scanner_$versao.py"
    python3 scanner_$versao.py
    echo
done | tee ../evidencias/q1_port_scanner.txt
