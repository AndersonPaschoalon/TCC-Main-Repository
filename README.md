# TCC — mini-HPC com Slurm

Infraestrutura como código (Ansible) de um mini-cluster HPC com Slurm
(`infra/`), e exercícios de treinamento de redes neurais (`src/`) para
rodar nele.

| Pasta     | Conteúdo                                                              |
|-----------|-----------------------------------------------------------------------|
| `infra/`  | Playbooks/roles Ansible (base, munge, slurm) + cenário Molecule       |
| `src/`    | Exercício `Ex01_ClassificationNetwork.py` (MNIST) + `Utils`/`TrainDataset` |
| `jobs/`   | Scripts de submissão Slurm (`sbatch`)                                 |
| `docs/`   | Especificação, processo (kanban), tutoriais                           |
| `scripts/`| Setup do ambiente (WSL2 + NVIDIA) e bootstrap de segredos             |

## Ambiente Python

Gerenciado com [uv](https://docs.astral.sh/uv/). Python fixado em 3.12
(`.python-version`): o TensorFlow ainda não tem wheel para 3.14.

```bash
uv sync --extra gpu      # com GPU NVIDIA (traz as libs CUDA via pip)
uv sync                  # só CPU
```

O grupo `dev` (instalado por padrão no `uv sync`) traz o CLI
[`kanban.md`](https://github.com/AndersonPaschoalon/kanban.md), usado para
manipular `docs/process/*/kanban.md`:

```bash
uv run kanban.md list docs/process/iac/kanban.md
```

## Ex01 — classificação binária sobre o MNIST

Treina um modelo e salva curvas de erro/acurácia, matriz de confusão,
exemplos mal classificados e o score em `--out-dir`.

| Opção       | Valores                                          | Default        |
|-------------|--------------------------------------------------|----------------|
| `--model`   | `mlp`, `linear-regression`, `cnn`, `vgg` (vários)| todos          |
| `--dataset` | `shape`, `odd-or-even`, `larger-or-eq-5` (vários)| todos          |
| `--epochs`  | inteiro                                          | 5              |
| `--debug`   | usa só 100 amostras (smoke test)                 | desligado      |
| `--out-dir` | pasta de saída                                   | `Ex_01/`       |

Tarefas: `shape` = arredondados (0,2,3,5,6,8,9) vs. retos (1,4,7);
`odd-or-even` = pares vs. ímpares; `larger-or-eq-5` = 0–4 vs. 5–9.

### Rodando localmente

```bash
cd src
uv run python Ex01_ClassificationNetwork.py --model mlp --dataset odd-or-even --epochs 2
uv run python Ex01_ClassificationNetwork.py --debug --epochs 1   # todos os modelos, rápido
```

Na primeira execução o MNIST é baixado para `~/.keras/datasets/`, e o
`vgg` baixa os pesos ImageNet do VGG16 (~60 MB) para `~/.keras/models/`.

> **GPU RTX série 50 (Blackwell, compute capability 12.0):** o
> TensorFlow 2.22 não traz kernels pré-compilados para ela e emite
> `CUDA kernels will be jit-compiled from PTX`. Funciona, mas a
> primeira execução fica mais lenta enquanto o JIT compila.

## Rodando o Ex01 via Slurm

O cluster de desenvolvimento é o cenário Molecule de `infra/`: dois
containers Docker com systemd, `ctl` (slurmctld) e `compute1` (slurmd,
2 CPUs, 2000 MB, sem GPU).

Duas limitações do cluster nesta fase:

- **Sem sistema de arquivos compartilhado** (NFS ainda não
  implementado): código, venv e saída do job têm de ser colocados à mão
  **no nó de compute**. O `sbatch` só envia o *script* do job ao
  controller; `--chdir`, `--output` e os arquivos que o job escreve
  são todos resolvidos no nó que executa.
- **Sem GPU no cluster** (`gpu_count: 0`, sem `gres.conf`): o
  treinamento roda em CPU.

### 1. Subir o cluster

```bash
cd infra
molecule converge          # cria ctl + compute1 e aplica site.yml; os containers ficam de pé
docker exec ctl sinfo -N -l    # compute1 deve aparecer "idle"
cd ..
```

(`molecule test` não serve aqui: ele destrói os containers no final.)

### 2. Preparar o nó de compute

Equivalente manual do que, no futuro, uma role Ansible + NFS fará:

```bash
# uv (binário estático) -- a imagem não tem curl nem pip
docker cp ~/.local/bin/uv compute1:/usr/local/bin/uv

# código + lockfile em /opt/tcc, e as pastas de log/resultado
docker exec compute1 mkdir -p /opt/tcc/logs /opt/tcc/results
tar -c --exclude=__pycache__ --exclude='*Zone.Identifier' \
    pyproject.toml uv.lock .python-version src \
  | docker exec -i compute1 tar -x -C /opt/tcc

# venv só com as dependências de runtime (CPU, sem o grupo dev)
docker exec -w /opt/tcc compute1 uv sync --frozen --no-dev
```

### 3. Submeter o job

O script `jobs/ex01_mnist.sbatch` pede 2 CPUs / 1500 MB / 30 min na
partição `lab`, e repassa seus argumentos para o
`Ex01_ClassificationNetwork.py`.

```bash
docker cp jobs/ex01_mnist.sbatch ctl:/root/ex01_mnist.sbatch
docker exec -w /root ctl sbatch ex01_mnist.sbatch --model mlp cnn --dataset odd-or-even --epochs 2
# Submitted batch job 1
```

### 4. Acompanhar

```bash
docker exec ctl squeue                       # fila (ST: PD = pendente, R = rodando)
docker exec ctl scontrol show job 1          # detalhes: estado, nó, tempo, recursos
docker exec compute1 tail -f /opt/tcc/logs/ex01-mnist-1.out   # log, no nó de compute
```

### 5. Recuperar os resultados

```bash
docker cp compute1:/opt/tcc/results/1 ./results-job-1
cat results-job-1/*_modelScore.txt
```

### 6. Derrubar o cluster

```bash
cd infra && molecule destroy
```

### Depois de reiniciar o PC

Os containers do Molecule não sobrevivem a um reboot (ficam
`Exited (255)`), mas o Molecule continua achando que estão criados e pula
o `create`. O `converge` então falha com um enganoso
`Failed to create temporary directory` / `UNREACHABLE` — é o
`docker exec` batendo num container parado. Recrie o cluster e refaça o
passo 2:

```bash
cd infra && molecule destroy && molecule converge
```

### Pré-requisito: `ansible-*` no PATH

O Molecule chama `ansible-config`/`ansible-playbook` pelo PATH. Com o
Molecule instalado via `uv tool`, exponha os executáveis do
`ansible-core` junto:

```bash
uv tool install molecule --with "molecule-plugins[docker]" --with-executables-from ansible-core
```

### Notas

- O job roda como `root` porque é submetido como `root` no `ctl`
  (usuários com UID/GID fixos entram com a role `users`).
- `--mem` é contabilizado pelo escalonador, mas não é *imposto* (sem
  `cgroup.conf` ainda). O `vgg` com o dataset completo passa de 2000 MB;
  no cluster de teste use `--debug` ou fique com `mlp`/`linear-regression`/`cnn`.
- Se o código em `src/` mudar, repita o `tar` do passo 2; se as
  dependências mudarem, repita também o `uv sync`.
