# IaC — mini-HPC (Slurm)

---

<!-- wip: 10 -->

---

## 🏁 Feito

#### ✅🖥️✨ Incremento 1 — Slurm mínimo: base + munge + slurm.conf reduzido + job trivial

Escopo (ver `docs/spec/1.iac.md`, seção 7, itens 1/3/8 reduzidos):

- Role `base` mínima: pacotes `slurmctld`/`slurmd`/`slurm-client` via
  apt (nomes a confirmar contra o repositório real do Ubuntu 24.04) +
  diretórios de estado (`/var/spool/slurmctld` dono `slurm`,
  `/var/spool/slurmd` dono `root`).
- Role `munge` mínima: chave fixa de desenvolvimento (sem Vault ainda
  -- Vault entra num incremento de hardening separado).
- Role `slurm` reduzida: `slurm.conf` só com identificação,
  `AuthType=auth/munge`, topologia de nós e partição -- sem
  `cgroup.conf`/`gres.conf`/fairshare/accounting ainda.
- Validação: critérios de aceite 2 e 3 da seção 8 (munge válido entre
  nós; `sinfo -N -l` com nós IDLE) + submissão de um job trivial
  (`srun hostname`).
- Ambiente: Ansible Molecule, imagens Docker com systemd (família
  `geerlingguy/docker-*-ansible`), `target_backend: docker`.

#### ✅🖥️🧪 Ex01 (MNIST) rodando local e via Slurm no cluster Molecule

Primeira carga real no Slurm mínimo, antes do Incremento 2.

- `pyproject.toml` na raiz (uv, Python 3.12, extra `gpu` com
  `tensorflow[and-cuda]`, grupo `dev` com `kanban-md`).
- `src/TrainDataset.py` recriado (não veio junto com o exercício);
  `Ex01_ClassificationNetwork.py` ganhou CLI (`--model/--dataset/
  --epochs/--debug/--out-dir`), backend Agg e correções pontuais.
- `jobs/ex01_mnist.sbatch` + passo a passo no `README.md`.
- Validado: job 1 (`mlp`+`cnn`, `odd-or-even`, 2 épocas) COMPLETED em
  `compute1`, ~55 s, acurácia de teste 0,98/0,99.
- Evidencia a falta de NFS (Incremento 7): código/venv/saída copiados à
  mão pro nó de compute.

---

## 🚧 Em andamento / próximo imediato

#### 🟡🖥️✨ Incremento 2 — role chrony (sincronismo de relógio)

Próximo incremento após o Slurm mínimo (card anterior) validado.

- Role `chrony`: sincronismo de relógio entre nós -- o munge rejeita
  credencial se os relógios divergirem (ver `docs/spec/1.iac.md`,
  seção 2, item 1).
- Baixa urgência no ambiente Molecule local (containers compartilham
  o relógio do host); primeiro item de hardening real antes de ir pra
  múltiplas VMs/bare-metal.

---

## 📋 Backlog

#### ⬜🖥️✨ Incremento 3 — role users (UID/GID fixos)

Cria os usuários de `cluster_users` (seção 5.1) com UID/GID fixos em
todos os nós -- pré-requisito das associações do `sacctmgr` (role
`slurm_accounting`). Ver `docs/spec/1.iac.md`, seção 7, item 2.

#### ⬜🖥️✨ Incremento 4 — GPU/isolamento (cgroup.conf + gres.conf)

`cgroup.conf` (seção 6.3) + `gres.conf` (seção 6.2), por nó com
`gpu_count > 0` via `host_vars/<hostname>.yml` (seção 5.2). Fecha o
critério de aceite 6 (seção 8) -- alocação real de GPU via
`srun --gres=gpu:1 nvidia-smi -L`.

#### ⬜🖥️✨ Incremento 5 — MariaDB + slurmdbd (accounting backend)

Role `mariadb` (banco `slurm_acct_db` + usuário `slurm`) e role
`slurmdbd` (`slurmdbd.conf`, seção 6.4) -- backend de accounting,
pré-requisito do critério 7. Ver seção 7, itens 5-6.

#### ⬜🖥️✨ Incremento 6 — slurm_accounting (sacctmgr + fairshare)

`sacctmgr` -- registro do cluster, criação da conta `slurm_account` e
associações de `cluster_users` (seção 7, itens 7 e 9) + pesos de
fairshare/priority no `slurm.conf` (seção 6.1, bloco Prioridade). Fecha
os critérios de aceite 5 e 7 (seção 8).

#### ⬜🖥️✨ Incremento 7 — role nfs_client (NAS compartilhado)

Monta o NAS (`nas.server:nas.export` em `nas.mount_point`, seção 5.1)
persistente via `/etc/fstab`, cria as pastas de `nas.dirs` (`run_once`).
Fecha o critério de aceite 8 (seção 8).

#### ⬜🖥️✨ Incremento 8 — Vault real (chave munge cifrada)

Substitui a chave munge fixa de desenvolvimento (Incremento 1) pela
chave real gerada via `scripts/secrets/bootstrap-secrets.sh` e cifrada
em `group_vars/all/vault.yml` (seção 5.3).

#### ⬜🖥️✨ Incremento 9 — validação final de idempotência

Segunda execução de `ansible-playbook site.yml` com `changed=0` em
todos os hosts -- critério de aceite 1 (seção 8). Roda só depois de
todas as roles acima implementadas.

---

## 🧊 Idea Pool

---

## 🗒️ Notas e Observações

(nada ainda)
