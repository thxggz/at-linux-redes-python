# AT Alternativo - Linux com Redes e Python (26T4)

Aluno: Henrique Amaral
Professor: LP Maia
Repositório com os códigos e as evidências: https://github.com/thxggz/at-linux-redes-python

## Ambiente

Usei o Ubuntu rodando dentro do WSL2 no meu notebook, conectado na rede de casa.

| Item | Configuração |
|---|---|
| Sistema | Ubuntu 26.04 LTS no WSL2 (Windows 11) |
| CPUs lógicas | 12 |
| Python | 3.14.4 |
| Pacotes | psutil 7.2.2 e scapy 2.8.0 (no venv do projeto) |
| Rede de casa | 192.168.0.0/24 (o Windows é o 192.168.0.12 e o roteador é o 192.168.0.1) |
| Rede do WSL | eth0 com IP 172.20.146.107/20 e MTU 1280; o WSL sai para a rede de casa por NAT do Windows |

## Questão 1 - Port scanner

Arquivos: `q1_port_scanner/scanner_monothread.py`, `scanner_multithread.py` e `scanner_multiprocessos.py`. Saída completa em `evidencias/q1_port_scanner.txt`.

Escolhi a subrede da minha casa, 192.168.0.0/24. As três versões fazem a mesma coisa:

1. Para cada IP de 192.168.0.1 até 192.168.0.254, mandam 1 ping (`ping -c 1 -W 1`) pelo `subprocess`. Se o código de retorno for 0, o host está ativo.
2. Para cada host ativo, tentam abrir uma conexão TCP em cada porta da lista com `connect_ex` (timeout de 0,5 s). Se retornar 0, a porta está aberta.
3. No final mostram só os hosts ativos, as portas abertas e o tempo total.

Portas verificadas: 20/21 (FTP), 22 (SSH), 23 (Telnet), 25 (SMTP), 53 (DNS), 80 (HTTP), 110 (POP) e 443 (HTTPS). O enunciado cita a porta 56 para o DNS, mas a porta padrão do DNS é a 53, então usei a 53.

A diferença entre as versões é só como os IPs são distribuídos:

- Monothread: um `for` verifica um IP de cada vez.
- Multithread: uma `threading.Thread` para cada IP (254 threads). Cada thread guarda o resultado numa lista compartilhada e no final o programa espera todas com `join()`.
- Multiprocessos: um `Pool` com 64 processos e `pool.map` distribuindo os 254 IPs entre eles.

Resultado:

| Versão | Hosts ativos | Portas abertas | Tempo total |
|---|---|---|---|
| Monothread | 192.168.0.1 e 192.168.0.15 | 192.168.0.1: 80 (HTTP) | 260,68 s |
| Multithread | 192.168.0.1 e 192.168.0.15 | 192.168.0.1: 80 (HTTP) | 4,54 s |
| Multiprocessos | 192.168.0.1 e 192.168.0.15 | 192.168.0.1: 80 (HTTP) | 5,44 s |

As três versões encontraram os mesmos hosts e portas, o que muda é o tempo.

Na versão monothread quase todo o tempo é espera: cada IP que não existe faz o ping esperar 1 segundo até desistir. São 252 IPs sem resposta, então só aí já são uns 252 segundos. O 192.168.0.15 ainda gasta 9 x 0,5 s = 4,5 s porque nenhuma porta respondeu.

Essa tarefa é IO-bound: o programa passa o tempo esperando a rede, não usando a CPU. Por isso as threads funcionam bem mesmo com o GIL, porque enquanto uma thread está esperando o ping ou o socket, as outras continuam. Com todas as esperas acontecendo ao mesmo tempo, o tempo total fica perto da espera mais longa (os 4,5 s do 192.168.0.15).

A versão com processos também ficou rápida, mas um pouco mais lenta que a de threads. Criar processo custa mais caro que criar thread, e com 64 processos para 254 IPs cada processo verifica uns 4 IPs em sequência (umas 4 "rodadas" de 1 segundo). Para uma tarefa IO-bound, processos não trazem vantagem sobre threads.

Uma limitação: o scanner só encontra quem responde ao ping. O meu próprio Windows (192.168.0.12) não apareceu porque o firewall do Windows bloqueia o ping por padrão. Celulares e TVs da rede também podem não responder.

## Questão 2 - HTTP sem e com SSL/TLS

Arquivos: `q2_http_ssl/servidor_http.py`, `cliente_http.py`, `servidor_https.py`, `cliente_https.py`, `gerar_certificado.sh` e `sniffer_http.py`. Saídas em `evidencias/q2_*.txt`.

Montei o mesmo laboratório da Aula 7: o servidor roda no Linux e o cliente roda no Windows. O servidor usa o `HTTPServer` com uma classe que herda de `BaseHTTPRequestHandler` e, quando recebe um GET, responde "Olá turma, conexão HTTP(S) estabelecida!". O cliente abre um socket, manda o GET e imprime a resposta.

A versão com TLS muda poucas linhas:

- No Linux, gerei a chave privada (`key.pem`) e o certificado autoassinado (`cert.pem`) com o OpenSSL: `openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes -subj "/CN=172.20.146.107" -addext "subjectAltName=IP:172.20.146.107,IP:127.0.0.1"`.
- No servidor, criei um contexto TLS com o certificado e a chave (`load_cert_chain`) e envelopei o socket do servidor com `wrap_socket(..., server_side=True)`.
- No cliente, copiei o `cert.pem` para a pasta dele, criei um contexto que confia nesse certificado (`create_default_context(cafile="cert.pem")`) e envelopei o socket com `wrap_socket(..., server_hostname=IP)`.

Para capturar o tráfego usei o Scapy (`sniffer_http.py`), rodando no Linux na interface `eth0`. Ele mostra o conteúdo de cada pacote que leva dados e avisa quando a mensagem do servidor aparece legível.

Sem TLS (porta 8080), dá para ler tudo:

```
[172.20.144.1:63787 -> 172.20.146.107:8080] 59 bytes
    GET / HTTP/1.1..Host: 172.20.146.107..Connection: close....
[172.20.146.107:8080 -> 172.20.144.1:63787] 133 bytes
    HTTP/1.0 200 OK..Server: BaseHTTP/0.6 Python/3.14.4..Date: Wed, 09 Dec 2026 00:12:19 GMT..Content-Type: text/plain; charset=utf-8....
[172.20.146.107:8080 -> 172.20.144.1:63787] 39 bytes
    Olá turma, conexão HTTP estabelecida!
    >>> A mensagem do servidor aparece em texto puro!
```

Com TLS (porta 4443), os mesmos dados passam criptografados e o sniffer só vê bytes sem sentido (trecho):

```
[172.20.144.1:50378 -> 172.20.146.107:4443] 517 bytes
    ........�..(Qq�..:��0I)��.�u�Vr�`..����夲� .�%Q.�d[�]ēRra��A�^v��D�...
[172.20.146.107:4443 -> 172.20.144.1:50378] 1392 bytes
    ...
```

Em nenhum pacote aparece o GET nem a frase do servidor, mas o cliente recebeu a resposta normalmente, porque ele tem a chave da sessão para descriptografar. O cliente também mostrou o que foi negociado no handshake do TLS:

```
Versão do protocolo: TLSv1.3
Cifra negociada: ('TLS_AES_256_GCM_SHA384', 'TLSv1.3', 256)
Certificado emitido para: ((('commonName', '172.20.146.107'),),)
```

Os primeiros pacotes da captura com TLS (517 e 1392 bytes) são o handshake do TLS: o cliente manda as cifras que suporta e o servidor responde com a cifra escolhida e o certificado. Depois disso, tudo vai criptografado com AES-256.

Uma observação: o IP e as portas continuam visíveis mesmo com TLS. O TLS protege o conteúdo (camada de aplicação), não os cabeçalhos IP e TCP, que os roteadores precisam ler para entregar o pacote.

## Questão 3 - Cliente/servidor TCP com psutil

Arquivos: `q3_cliente_servidor_psutil/servidor.py` e `cliente.py`. Saídas em `evidencias/q3_cliente.txt` e `evidencias/q3_servidor.txt`.

O cliente mostra o menu, lê a opção e manda para o servidor um JSON no formato `{"opcao": "1"}`. O servidor usa um `match` para chamar a função daquela opção e devolve um JSON com `status` e `dados`. O cliente imprime o JSON formatado com `json.dumps(..., indent=2)`. Se a opção não existir (testei com a 9), o servidor devolve `{"status": "erro", "motivo": "Opcao invalida"}`.

Cada opção tem a sua função no servidor:

| Opção | Função | O que o servidor envia |
|---|---|---|
| 1. CPUs | `info_cpus()` | núcleos físicos e lógicos, frequência, uso total e uso de cada CPU |
| 2. Memória RAM e virtual | `info_memoria()` | total, usada, disponível e % da RAM e da swap |
| 3. Discos | `info_discos()` | cada partição com dispositivo, ponto de montagem, tipo, tamanho e % de uso |
| 4. Processos | `info_processos()` | total de processos e PID, nome, usuário e status de cada um |
| 5. Processos Top 5 CPU | `info_top5_cpu()` | os 5 processos que mais usaram CPU em 1 segundo |
| 6. Redes | `info_redes()` | cada interface com IPv4, se está ativa e MB enviados/recebidos |
| 7. Conexões de rede ativas (minha escolha) | `info_conexoes()` | cada conexão TCP do servidor com endereço local, endereço remoto, status e PID do processo |
| 8. Sair | (no cliente) | fecha a conexão |

Escolhi as conexões de rede para a opção 7 porque têm tudo a ver com a matéria. No teste, ela mostrou o próprio servidor ouvindo na porta 9600 (`LISTEN`), a conexão com o cliente aparecendo dos dois lados (`127.0.0.1:9600 -> 127.0.0.1:33744` e o inverso, `ESTABLISHED`), uma conexão anterior já encerrada (`TIME_WAIT`) e o resolvedor de DNS do Linux ouvindo na porta 53.

Duas coisas que precisei tratar:

- No Top 5, o `cpu_percent()` de um processo sempre retorna 0 na primeira chamada, porque ele mede o uso desde a chamada anterior. Por isso a função chama uma vez para todos os processos, espera 1 segundo e chama de novo. No teste deixei o comando `yes` rodando para gerar carga, e ele apareceu em primeiro com 99,8% de CPU.
- A resposta da opção 4 (lista de processos) tem mais de 4 KB, e um único `recv()` não garante receber a mensagem inteira. Usei o mesmo framing da Aula 10: antes do JSON vão 4 bytes com o tamanho (`pack("!I", ...)`), e quem recebe lê primeiro esses 4 bytes e depois lê até completar o tamanho informado.

## Questão 4 - Three-way handshake e MSS

Arquivos: `q4_three_way_handshake/servidor_tcp.py`, `cliente_tcp.py` e `sniffer_handshake.py`. Saídas em `evidencias/q4_*.txt`.

O sniffer usa o `sniff()` do Scapy com o filtro `tcp port 9000` e mostra os três pacotes da abertura da conexão:

1. SYN: o cliente pede a conexão e manda o seu número de sequência inicial.
2. SYN-ACK: o servidor aceita, manda o número de sequência dele e confirma o do cliente (Ack = Seq do cliente + 1).
3. ACK: o cliente confirma o número de sequência do servidor (Ack = Seq do servidor + 1). A partir daqui a conexão está estabelecida.

O MSS aparece nas opções TCP do SYN e do SYN-ACK. Cada lado anuncia o maior segmento que consegue receber, e quem envia usa o menor dos dois. O MSS vem do MTU da interface menos 40 bytes (20 do cabeçalho IP + 20 do cabeçalho TCP).

Fiz dois testes.

Teste 1, cliente e servidor na mesma máquina (interface `lo`, MTU 65536):

```
1/3 SYN      127.0.0.1:33698 -> 127.0.0.1:9000  Seq: 3929446998  Ack: 0           MSS anunciado: 65495
2/3 SYN-ACK  127.0.0.1:9000 -> 127.0.0.1:33698  Seq: 1198069223  Ack: 3929446999  MSS anunciado: 65495
3/3 ACK      127.0.0.1:33698 -> 127.0.0.1:9000  Seq: 3929446999  Ack: 1198069224
```

Os dois lados anunciaram 65495 (65536 - 40). Na `lo` o Scapy vê cada pacote duas vezes (saída e entrada), então o sniffer só aceita cada etapa na ordem SYN, SYN-ACK, ACK para não repetir.

Teste 2, servidor e sniffer no Linux (eth0, MTU 1280) e cliente no Windows, conectando no IP do WSL (172.20.146.107). É o mais parecido com duas máquinas diferentes:

```
1/3 SYN      172.20.144.1:59284 -> 172.20.146.107:9000  Seq: 46213164    Ack: 0           MSS anunciado: 1460
2/3 SYN-ACK  172.20.146.107:9000 -> 172.20.144.1:59284  Seq: 4114051007  Ack: 46213165    MSS anunciado: 1240
3/3 ACK      172.20.144.1:59284 -> 172.20.146.107:9000  Seq: 46213165    Ack: 4114051008

MSS do cliente: 1460 | MSS do servidor: 1240
MSS usado na troca de dados: 1240 bytes
```

O Windows anunciou 1460 (Ethernet, MTU 1500 - 40) e o Linux anunciou 1240 (MTU 1280 do WSL - 40). Foi usado o menor, 1240. Confirmei pelo próprio servidor com `getsockopt(IPPROTO_TCP, TCP_MAXSEG)`, que mostrou `1240 bytes` (`evidencias/q4_servidor_eth0.txt`).

No teste da `lo` o `TCP_MAXSEG` do servidor mostrou 32768, menor que os 65495 anunciados. O MSS do handshake é o teto, e o kernel pode usar um valor menor que ele. Como na `lo` o MSS é enorme e não representa uma rede de verdade (o professor comentou isso na aula), considero o teste 2 o resultado principal.

## Questão 5 - Networking was HARD until I Learned these 20 Concepts

Para mim os conceitos mais importantes do artigo são DNS, HTTPS, portas, NAT, latência e a diferença entre TCP e UDP. Foram os que eu já encontrei na prática, mesmo antes de saber o nome deles. A história que o autor conta no começo, do serviço Spring Boot que não achava o PostgreSQL no Docker porque usava `localhost`, resume bem a ideia: dá para usar e programar coisas em rede bastante tempo sem entender rede, até alguma coisa dar errado.

DNS foi o que mais me ensinou. Eu refiz o site do escritório de advocacia da minha mãe e precisei migrar o domínio .com.br, que está no registro.br, para apontar para a Vercel, onde o site novo está hospedado. Tive que trocar os servidores de DNS (nameservers) do domínio, que antes eram da hospedagem antiga, pelos da Vercel. Foi aí que entendi na prática a diferença entre registrar o domínio e quem responde pelo DNS dele. Junto veio o HTTPS: o site novo passou a funcionar com certificado TLS no domínio, e o `www` precisou de uma regra de redirecionamento separada para cair no domínio principal.

Latência eu conheci do pior jeito: jogando online com muito lag. É comum achar que lag é só internet lenta, mas latência, largura de banda e vazão são coisas diferentes. Uma conexão pode ter muita banda para baixar arquivos e mesmo assim demorar para cada pacote ir e voltar até o servidor do jogo, que é o que faz o personagem "travar". Também entendi por que jogos usam muito UDP: um pacote com a posição do jogador que chega atrasado já não serve para nada, então não vale a pena esperar o TCP retransmitir. É a mesma ideia que o professor mostrou na Aula 10, em que o UDP não garante nada e, se quiser confirmação, a própria aplicação tem que fazer.

Portas eu uso no dia a dia: acesso uma VPS Linux por SSH, que usa a porta 22. Neste AT, o port scanner da questão 1 mostrou bem que cada serviço fica numa porta (o roteador de casa respondeu na 80, que é a página de configuração dele). NAT eu também vi aqui: o Linux que eu uso fica no WSL, numa rede virtual 172.20.x.x dentro do Windows, e sai para a minha rede de casa por NAT. No teste do handshake, o cliente do Windows apareceu para o servidor com o IP 172.20.144.1, que é o endereço do Windows nessa rede virtual, e não com o 192.168.0.12 da rede de casa. E o firewall do Windows explica por que o meu próprio computador não apareceu no scanner: ele bloqueia ping por padrão.
