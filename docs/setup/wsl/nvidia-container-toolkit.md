# NVIDIA Container Toolkit no Docker nativo do WSL2

Habilita `--gpus all` no Docker nativo do WSL2 (daemon subido via
`service docker start`/`sudo service docker restart`), não o Docker
Desktop. Necessário para qualquer role Ansible que precise expor GPU a
um container de teste (Molecule) sem depender do Docker Desktop, que
trava (`panic`/segfault) quando acessado deste shell WSL2 — provável
integração WSL não habilitada no Docker Desktop do Windows.

## Pré-requisitos

- `nvidia-smi` já funcional no WSL2 diretamente (sem container) —
  confirma que o driver NVIDIA do lado Windows está correto.
- Docker nativo do WSL2 instalado e no contexto `default` (não
  `desktop-linux`).

## Instalação

```bash
# 1. Chave e repositório oficial do NVIDIA Container Toolkit
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

# 2. Instalar o toolkit
sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# 3. Configurar o runtime do Docker nativo para usar o toolkit
sudo nvidia-ctk runtime configure --runtime=docker

# 4. Reiniciar o daemon do Docker nativo
sudo service docker restart
```

## Validação

```bash
docker run --rm --gpus all nvidia/cuda:12.2.0-base-ubuntu22.04 nvidia-smi
```

Saída esperada: tabela do `nvidia-smi` rodando de dentro do container,
listando a GPU real da máquina host.

## Confirmado em

- Máquina: `avell` (WSL2, Ubuntu 22.04 jammy).
- GPU: NVIDIA GeForce RTX 5050 (laptop).
- `nvidia-container-toolkit` 1.20.2-1.
- Data: 2026-12-08.

## Limitação conhecida

Sem MIG (não suportado pela RTX 5050), não há isolamento real de GPU
entre containers/nós simulados compartilhando a mesma placa — válido
para testar orquestração e scheduling, não para isolamento de
hardware.
