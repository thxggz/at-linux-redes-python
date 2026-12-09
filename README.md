# AT Alternativo - Linux com Redes e Python (26T4)

Aluno: Henrique Amaral
Professor: LP Maia

As respostas e a análise dos resultados estão no `RELATORIO.md`. A saída de cada execução está na pasta `evidencias/`.

## Estrutura

```
q1_port_scanner/            Questão 1 - port scanner monothread, multithread e multiprocessos
q2_http_ssl/                Questão 2 - cliente/servidor HTTP sem e com SSL/TLS + captura do tráfego
q3_cliente_servidor_psutil/ Questão 3 - cliente com menu e servidor com psutil (mensagens em JSON)
q4_three_way_handshake/     Questão 4 - sniffer com Scapy mostrando o three-way handshake e o MSS
evidencias/                 Saídas das execuções
RELATORIO.md                Respostas, resultados e a questão 5
```

## Ambiente

Tudo foi executado no Ubuntu 26.04 rodando no WSL2, com Python 3.14.

```
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

O Scapy precisa de root para capturar pacotes, então os sniffers são executados com `sudo ./venv/bin/python ...`.

## Como executar

Questão 1 (não precisa do venv, só usa a biblioteca padrão):

```
cd q1_port_scanner
python3 scanner_monothread.py
python3 scanner_multithread.py
python3 scanner_multiprocessos.py
```

Questão 2 (servidor e sniffer no Linux; o cliente pode rodar no Windows, como na aula, ou no próprio Linux):

```
cd q2_http_ssl
bash gerar_certificado.sh <ip_do_linux>                  # só para o HTTPS (gera key.pem e cert.pem)

python3 servidor_http.py                                 # terminal 1 (ou servidor_https.py)
sudo ../venv/bin/python sniffer_http.py eth0 8080        # terminal 2 (porta 4443 para o HTTPS)
python cliente_http.py <ip_do_linux>                     # terminal 3 (ou cliente_https.py, com o cert.pem na pasta)
```

Questão 3 (dois terminais):

```
cd q3_cliente_servidor_psutil
../venv/bin/python servidor.py     # terminal 1
../venv/bin/python cliente.py      # terminal 2
```

Questão 4 (três terminais):

```
cd q4_three_way_handshake
python3 servidor_tcp.py                                  # terminal 1
sudo ../venv/bin/python sniffer_handshake.py lo          # terminal 2
python3 cliente_tcp.py 127.0.0.1                         # terminal 3
```

Para ver um MSS real de rede, o sniffer é executado na `eth0` e o cliente roda em outra máquina (no meu caso, o Windows), apontando para o IP do Linux.

Os arquivos `rodar_*.sh` de cada pasta executam tudo de uma vez e gravam a saída em `evidencias/`.
