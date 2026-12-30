# Exemplos didáticos de Ansible

Material de estudo escrito por nós mesmos — complementa
`docs/bib/tutorial/apostila_slurm.pdf` (material externo), mas aqui o
alvo é um conceito por vez, isolado do resto. Nenhum destes exemplos
tem inventário real nem é pensado pra rodar: hosts, grupos e pacotes
são fictícios, só pra deixar o conceito visível no código sem
depender do estado (sempre mutável) do nosso `infra/` real.

Cada arquivo é autocontido e progressivo — o exemplo N assume os
conceitos do exemplo N-1:

1. [`01-pacote-apt-host-fictício.md`](01-pacote-apt-host-ficticio.md)
   — a unidade mínima: um play, uma task, um host.
2. [`02-grupos-e-when.md`](02-grupos-e-when.md) — vários hosts, grupos
   de inventário, e uma task list compartilhada com `when:` pra
   divergir por grupo.
3. [`03-plays-separados-por-grupo.md`](03-plays-separados-por-grupo.md)
   — o mesmo resultado do exemplo 2, só que com plays/roles
   separados por grupo em vez de `when:` — lado a lado, pra comparar.
4. [`04-template-handler-inventario-como-fonte-unica.md`](04-template-handler-inventario-como-fonte-unica.md)
   — template Jinja2 + handler, e por que a lista de nós de um config
   gerado deve vir do inventário (`groups`/`hostvars`) em vez de
   duplicada em outro lugar.

Onde um exemplo espelha uma decisão já tomada no projeto real, o texto
aponta pro arquivo correspondente em `infra/` — mas a volta nunca
acontece: nenhum comentário dentro de `infra/` referencia este
diretório.
