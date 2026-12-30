# Exemplo 3 — plays separados por grupo

Mesmo cenário do exemplo 2 (mesmo inventário, mesmos três pacotes
fictícios), só que resolvido de outro jeito: em vez de uma role
compartilhada com `when:` espalhado, cada grupo ganha seu próprio play
e sua própria role.

## Playbook

```yaml
# site.yml
---
- name: pacote base -- todos os hosts
  hosts: all
  become: true
  roles:
    - base-fake

- name: provisiona o controller
  hosts: controller
  become: true
  roles:
    - controlador-fake

- name: provisiona o compute
  hosts: compute
  become: true
  roles:
    - computador-fake
```

## Roles

```yaml
# roles/base-fake/tasks/main.yml
---
- name: instala o pacote base
  ansible.builtin.apt:
    name: pacote-base-fake
    state: present
```

```yaml
# roles/controlador-fake/tasks/main.yml
---
- name: instala o pacote de controller
  ansible.builtin.apt:
    name: servidor-central-fake
    state: present
```

```yaml
# roles/computador-fake/tasks/main.yml
---
- name: instala o pacote de compute
  ansible.builtin.apt:
    name: agente-local-fake
    state: present
```

Repare que nenhuma destas duas roles tem `when:` — a divergência por
grupo já foi resolvida em `site.yml`, pelo `hosts:` de cada play. Não
tem como `controlador-fake` rodar sem querer num host `compute`: o
play nem alveja esse grupo.

## Comparando com o exemplo 2

Mesmo resultado final, dois jeitos de chegar lá:

| | Exemplo 2 (`when:`) | Exemplo 3 (plays separados) |
|---|---|---|
| Tasks compartilhadas | 1 role, 1 task list | precisa de uma role "base" à parte só pra elas |
| Onde a task é skipada | dentro da role, por host, em tempo de execução | nunca é skipada -- o play simplesmente não roda lá |
| Blast radius de um grupo | só fica visível lendo `when:` dentro da role | visível direto em `site.yml`, sem abrir a role |
| Esquecer o `when:` numa task nova | roda em todo mundo por engano, silenciosamente | impossível -- o play já restringe o `hosts:` |
| Nº de roles pro mesmo cenário | 1 | 3 (base + 1 por grupo) |

Nenhuma das duas é "mais certa" em geral — é proporcional ao tamanho
da divergência. Com 2 pacotes fictícios divergentes e 1 compartilhado,
tanto faz; o `infra/` real usa `when:` dentro de `base` (divergência
pequena: 2 de 7 tasks) e, ao mesmo tempo, roles inteiras separadas
pra `chrony`/`nfs_client`/`slurmdbd` (divergência grande: a role inteira
só faz sentido pra um grupo). As duas abordagens convivem no mesmo
projeto, cada uma onde se encaixa melhor.
