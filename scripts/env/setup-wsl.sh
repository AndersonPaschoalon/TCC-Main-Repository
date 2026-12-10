#!/usr/bin/env bash
# Instala o NVIDIA Container Toolkit no Docker NATIVO do WSL2 (daemon subido
# via `service docker start`, contexto "default" -- não o Docker Desktop,
# contexto "desktop-linux", que tem seu próprio mecanismo de GPU e não é
# afetado por este script). Ver docs/setup/wsl/nvidia-container-toolkit.md
# para o contexto completo e a saída esperada de cada passo.
set -euo pipefail

# Dependente de hardware/driver -- só usada no passo de validação no fim do
# script, não na instalação em si. Troque livremente por qualquer imagem CUDA
# compatível com o driver NVIDIA já instalado no lado Windows.
VALIDATION_IMAGE="${VALIDATION_IMAGE:-nvidia/cuda:12.2.0-base-ubuntu22.04}"

KEYRING_PATH="/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg"
REPO_LIST_PATH="/etc/apt/sources.list.d/nvidia-container-toolkit.list"

# 1. Baixa a chave de assinatura do repositório oficial do NVIDIA Container
#    Toolkit e grava num keyring dedicado (não no chaveiro apt global).
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o "$KEYRING_PATH"

# 2. Registra o repositório apt do toolkit, referenciando o keyring do passo
#    1 (`signed-by=`) -- o mesmo repo "stable/deb" serve qualquer versão de
#    Ubuntu/WSL2, não precisa trocar por distro.
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed "s#deb https://#deb [signed-by=$KEYRING_PATH] https://#g" | \
  sudo tee "$REPO_LIST_PATH" > /dev/null

# 3. Instala o toolkit em si (libnvidia-container1, libnvidia-container-tools,
#    nvidia-container-toolkit-base, nvidia-container-toolkit).
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 4. Configura o runtime `nvidia` no Docker NATIVO (escreve/atualiza
#    /etc/docker/daemon.json) -- não toca na configuração do Docker Desktop.
sudo nvidia-ctk runtime configure --runtime=docker

# 5. Reinicia o daemon do Docker nativo pra aplicar o daemon.json do passo 4.
sudo service docker restart

# 6. Validação: se a tabela do nvidia-smi aparecer rodando de dentro do
#    container, o runtime `nvidia` está funcional no Docker nativo.
docker run --rm --gpus all "$VALIDATION_IMAGE" nvidia-smi
