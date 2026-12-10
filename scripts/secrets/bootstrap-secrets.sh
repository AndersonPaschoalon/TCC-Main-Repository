#!/usr/bin/env bash
# Gera a chave munge (1024 bytes aleatórios, base64) e cifra com Ansible
# Vault. Ação de dia-0, rodada manualmente UMA ÚNICA VEZ -- nunca faz parte
# de um playbook idempotente: regerar a chave numa reconvergência invalidaria
# a autenticação de todo o cluster já formado. Ver docs/spec/1.iac.md, seção
# 5.3, e docs/process/_epic/hpc-iac.md.
set -euo pipefail

# Caminho do arquivo de variáveis cifradas de destino e da senha do Vault --
# ajustáveis via variável de ambiente; os defaults assumem a estrutura de
# infra/ descrita na seção 4 da spec (ainda não existe no incremento atual).
VAULT_FILE="${VAULT_FILE:-infra/group_vars/all/vault.yml}"
VAULT_PASSWORD_FILE="${VAULT_PASSWORD_FILE:-infra/.vault_pass}"

# Chave simétrica do munge: 1024 bytes de /dev/urandom, codificados em
# base64 numa linha só (-w0) -- formato exigido por munge.key.
MUNGE_KEY_B64="$(dd if=/dev/urandom bs=1 count=1024 2>/dev/null | base64 -w0)"

if [ ! -f "$VAULT_PASSWORD_FILE" ]; then
  # Vault ainda não configurado (ex.: incremento atual, que usa chave fixa de
  # desenvolvimento) -- imprime o valor em texto puro com aviso, em vez de
  # falhar silenciosamente ou escrever sem cifrar.
  echo "Aviso: $VAULT_PASSWORD_FILE não existe -- Vault ainda não configurado." >&2
  echo "Guarde este valor com cuidado (ainda em texto puro):" >&2
  echo "$MUNGE_KEY_B64"
  exit 0
fi

mkdir -p "$(dirname "$VAULT_FILE")"

# ansible-vault encrypt_string já gera o bloco YAML pronto (nome + valor
# cifrado) -- só anexa no arquivo de destino.
ansible-vault encrypt_string \
  --vault-password-file "$VAULT_PASSWORD_FILE" \
  --name vault_munge_key_b64 \
  "$MUNGE_KEY_B64" >> "$VAULT_FILE"

echo "Escrito em $VAULT_FILE (variável vault_munge_key_b64)."
