# Exemplo 2 — grupos de inventário e `when:`

Agora temos mais de um host, com papéis diferentes (`controller` e
`compute` — os mesmos nomes de grupo que usamos em `infra/`, de
propósito, pra deixar claro que isto é uma versão simplificada do
projeto real, com hosts e pacotes fictícios).

## Inventário

```yaml
# inventory.yml -- fictício: nenhum destes hosts existe de fato.
all:
  children:
    controller:
      hosts:
        ctl-fake:
          ansible_host: 203.0.113.10
    compute:
      hosts:
        node-fake-1:
          ansible_host: 203.0.113.11
        node-fake-2:
          ansible_host: 203.0.113.12
```

## Playbook

```yaml
# site.yml
---
- name: provisiona o cluster fictício
  hosts: all
  become: true
  roles:
    - pacotes
```

## Role

```yaml
# roles/pacotes/tasks/main.yml
---
- name: instala o pacote base (todos os hosts)
  ansible.builtin.apt:
    name: pacote-base-fake
    state: present

- name: instala o pacote de controller (só controller)
  ansible.builtin.apt:
    name: servidor-central-fake
    state: present
  when: "'controller' in group_names"   # group_names é a lista de grupos do
                                        # inventário a que ESTE host pertence
                                        # -- vem direto da estrutura acima
                                        # (children: controller/compute), não
                                        # de nenhum fato coletado do host.

- name: instala o pacote de compute (só compute)
  ansible.builtin.apt:
    name: agente-local-fake
    state: present
  when: "'compute' in group_names"
```

## Como isso executa, na prática

Dentro de um mesmo play (`hosts: all`), o Ansible roda **task por
task, em lote** — a task 1 roda em todos os hosts alvejados antes da
task 2 começar em qualquer um deles. Não é host por host.

```
TASK [instala o pacote base (todos os hosts)] **********************
changed: [ctl-fake]
changed: [node-fake-1]
changed: [node-fake-2]

TASK [instala o pacote de controller (só controller)] **************
changed: [ctl-fake]
skipping: [node-fake-1]        # when: deu falso -- reportado, não escondido
skipping: [node-fake-2]

TASK [instala o pacote de compute (só compute)] *********************
skipping: [ctl-fake]
changed: [node-fake-1]
changed: [node-fake-2]
```

Cada host avalia o `when:` sozinho, usando só o próprio `group_names`
— por isso `ctl-fake` pula a terceira task e os dois `node-fake-*`
pulam a segunda, no mesmo lote de execução.

## Quando isso vale a pena

`when:` compensa quando a divergência é pequena — aqui, 2 das 3 tasks
são sempre iguais pros dois grupos, e só uma diverge por grupo. Essa é
a mesma proporção do nosso `infra/roles/base/tasks/main.yml` real: a
maior parte das tasks roda em todos os hosts, só uma minoria diverge
por grupo via `when:`.

Quando a divergência é grande (a maioria das tasks é diferente por
grupo), o `when:` espalhado começa a esconder mais do que mostra — o
exemplo 3 mostra a alternativa pra esse caso.
