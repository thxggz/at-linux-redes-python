# Gera a chave privada (key.pem) e o certificado digital autoassinado (cert.pem) do servidor
# Uso: bash gerar_certificado.sh <ip_do_servidor>     (descobrir o IP com: ip -4 address show)
#
# req -x509          gera um certificado autoassinado
# -newkey rsa:2048   cria uma chave RSA nova de 2048 bits
# -keyout / -out     arquivos da chave privada e do certificado
# -days 365          validade de 1 ano
# -nodes             não protege a chave com senha (o servidor sobe sem pedir senha)
# -subj "/CN=..."    common name: o endereço do servidor
# subjectAltName     endereços aceitos para o servidor (o IP da máquina e o 127.0.0.1)

IP=${1:-127.0.0.1}

openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 365 -nodes \
    -subj "/CN=$IP" -addext "subjectAltName=IP:$IP,IP:127.0.0.1"
