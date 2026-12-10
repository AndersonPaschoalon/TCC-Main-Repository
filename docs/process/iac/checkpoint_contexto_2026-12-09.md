# Checkpoint de contexto — 2026-12-09

Retrato de um momento, não um kanban — pode ficar desatualizado e tudo
bem. Objetivo: não perder o fio da meada no IaC do mini-HPC (épico 🖥️
`hpc-iac`, `docs/process/_epic/hpc-iac.md`) e no acompanhamento
didático em paralelo.

## Branch atual

`feat/dev_infra_inicial`. Nada commitado ainda do trabalho desta
sessão -- `git status` mostra `infra/`, `scripts/`, `docs/setup/`,
`docs/process/` como untracked, e `docs/spec/1.iac.md` modificado
(achado de sessão anterior, seção 4 `slurm-lab/` → `infra/`, não fui eu
quem mudou, só sinalizando pra não se perder na hora do commit).

## Estado do Incremento 1 (🏁 Feito no kanban)

Implementado e validado via Molecule (driver Docker, 2 instâncias --
`ctl`/controller, `compute1`/compute, imagem
`geerlingguy/docker-ubuntu2404-ansible`):

- Roles `base` (pacotes Slurm + diretórios de estado + `/etc/hosts`),
  `munge` (chave fixa de dev, sem Vault ainda), `slurm` (config
  reduzida: `ProctrackType=proctrack/linuxproc`, sem cgroup/gres/
  fairshare/accounting).
- `molecule test` completo passou: idempotência (zero mudanças na
  segunda convergência) + verify (`sinfo` com nó IDLE, `srun hostname`
  rodando).

**3 problemas reais encontrados e corrigidos neste host (WSL2 + Docker
29.7.2), todos achados empiricamente, não por suposição:**

1. `cgroupns_mode: host` sozinho não propaga o cgroup2 real do host
   pro container -- precisa do bind mount explícito
   `/sys/fs/cgroup:/sys/fs/cgroup:rw` (sem isso, systemd morria com
   exit 255 no boot). Corrigido em `molecule/default/molecule.yml`.
2. Rede Docker padrão do Molecule não faz DNS entre containers --
   `compute1` não resolvia a partir de `ctl`. Corrigido com uma task
   de `/etc/hosts` via `blockinfile` na role `base` (mesma solução
   serve pra bare-metal sem DNS interno -- já antecipado na spec,
   seção 9, obs. 8).
3. `/etc/hosts` é bind-mount do Docker, não aceita a troca atômica por
   `rename()` que os módulos usam por padrão (`[Errno 16] Device or
   resource busy`). Corrigido com `unsafe_writes: true` (workaround
   documentado do próprio Ansible pra esse caso).

## Ferramental instalado nesta máquina

- `molecule` + `ansible-core` + `molecule-plugins[docker]`, via
  `uv tool install molecule --with molecule-plugins[docker] --with
  ansible-core` -- um único venv gerenciado pelo uv.
- **Pendência**: só o shim `molecule` fica em `~/.local/bin` (no
  PATH); `ansible-playbook`/`ansible-config`/etc. ficam em
  `~/.local/share/uv/tools/molecule/bin/`, que **não** está no PATH
  por padrão. Eu uso `export PATH=".../molecule/bin:$PATH"` manualmente
  em cada comando nesta sessão. Tentei adicionar isso ao `~/.bashrc` do
  usuário e fui bloqueado pelo classificador de modo automático
  (edição de arquivo de inicialização de shell) -- pendente pro
  usuário rodar, se quiser persistência no terminal próprio:
  ```bash
  echo 'export PATH="$HOME/.local/share/uv/tools/molecule/bin:$PATH"' >> ~/.bashrc
  ```
- Collections Ansible instaladas: `community.docker`, `ansible.posix`
  (+ `community.general`, `community.library_inventory_filtering_v1`
  como dependências transitivas).
- `ansible-galaxy` dependency manager do Molecule: usa `requirements.yml`
  (roles) e `collections.yml` (collections) como nomes padrão
  **diferentes** -- não compartilham a mesma opção `requirements-file`
  (achado ao investigar um warning "Missing collections requirements
  file"). Nosso cenário usa só `collections.yml` (não usamos nenhuma
  role de terceiro via Galaxy).

## Kanban (`docs/process/iac/kanban.md`, épico `hpc-iac`)

- 🏁 Feito: Incremento 1.
- 🚧 Em andamento: Incremento 2 (role `chrony`) -- **ainda não
  iniciado de fato**, só movido de seção; nenhuma linha de código
  escrita ainda pra ele.
- 📋 Backlog: Incrementos 3-9 (users, GPU/cgroup, MariaDB/slurmdbd,
  slurm_accounting, nfs_client, Vault real, validação final de
  idempotência).

## Acompanhamento didático em paralelo (não é trabalho de implementação)

O usuário conhece Ansible superficialmente e está pedindo explicação
task a task do que já foi implementado no Incremento 1, com o padrão
"com Ansible fazemos assim <>; sem Ansible seria `ssh` + `sudo apt
install`...". Já cobertos (nesta ordem, com correções de entendimento
onde necessário): o que é o Molecule de fato (driver Docker simulando
bare-metal, não o Molecule em si); `site.yml` = uma playbook com várias
plays, `ansible-playbook site.yml` (não `ansible site.yml`); `name` é
rótulo livre; `hosts`/`become` (become = sudo); por que `base` não
"registra" nós (quem registra é o `slurm.conf`, role `slurm`, não
`base`) e a confusão do inventário real vazio vs. inventário
dinâmico do Molecule; `blockinfile` (bloco marcado, idempotente) +
`unsafe_writes`; `when: "'grupo' in group_names"`; módulo `apt`
(idempotente de verdade); módulo `file` com `state: directory` (não é
`touch`, é mais `mkdir -p` + `chown` + `chmod`, com checagem de estado
atual antes de agir).

**Ainda não coberto** (explicitamente adiado pelo usuário --
"vamos focar na compreensão geral... ir adentrando cada detalhe"):
role `munge` em si (o `copy` com `b64decode`, por que a chave fica
fora do Vault por enquanto), role `slurm` (o `template` + `notify` +
`handlers`, o loop Jinja2 do `NodeName`/`PartitionName`), e o próprio
`molecule.yml` (explicitamente definido como "não entrar nos meandros"
por enquanto).

## Lado mlops_platform (repositório irmão, cruzado nesta mesma janela)

Sem relação direta com este épico, registrado aqui só porque foi
resolvido na mesma interação: `feat/formaliza-processo-kanban-epico`
já tinha sido mergeada em `main` (merge `72f52d8`) sem que
percebêssemos; um commit órfão (repos.txt + checkpoint de
deploy-normalization) foi empurrado pra essa mesma branch remota
(ainda sem MR aberto pra ele). Novo branch
`feat/manager-frontend-selecionavel` criado a partir do `main`
atualizado, para uma feature nova e não relacionada (frontend de chat
substituível na Manager, registrado como card no kanban do
`marketplace`, épico reaberto pra "em andamento").
