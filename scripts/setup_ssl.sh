#!/bin/bash
# Script de automação de SSL para o SAGA Platform
DOMAIN="coeam.inpe.br"
SSL_DIR="/etc/ssl/saga"

sudo mkdir -p $SSL_DIR
sudo openssl req -x509 -nodes -days 3650 -newkey rsa:2048 \
  -keyout $SSL_DIR/saga.key \
  -out $SSL_DIR/saga.crt \
  -subj "/C=BR/ST=Para/L=Belem/O=INPE/CN=$DOMAIN" \
  -addext "subjectAltName = DNS:$DOMAIN"

echo "Certificado gerado em $SSL_DIR"