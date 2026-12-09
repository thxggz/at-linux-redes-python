# Sobe o servidor, executa o cliente passando todas as opções do menu e salva a saída em evidencias/
cd "$(dirname "$0")"
PY="$(cd .. && pwd)/venv/bin/python"
# -u desliga o buffer da saída, para o log do servidor ser gravado na hora
$PY -u servidor.py > ../evidencias/q3_servidor.txt 2>&1 &
PID_SERVIDOR=$!
# Carga de CPU para a opção 5 (Top 5) mostrar algum processo usando CPU
timeout 20 yes > /dev/null &
sleep 1
printf "1\n2\n3\n4\n5\n6\n7\n9\n8\n" | $PY cliente.py > ../evidencias/q3_cliente.txt 2>&1
sleep 1
kill $PID_SERVIDOR
