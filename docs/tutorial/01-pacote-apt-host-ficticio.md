# Exemplo 1 — instalar um pacote num host fictício

A unidade mínima de um projeto Ansible: um inventário com um host, um
playbook com um play, um play com uma task. Sem grupos, sem `when:`,
sem variável nenhuma — só pra fixar o vocabulário básico antes de
complicar.

## Inventário

```yaml
# inventory.yml -- fictício: "web01" não existe em lugar nenhum, é só
# um nome pra ilustrar como o Ansible referencia um host.
all:
  hosts:
    web01:
      ansible_host: 203.0.113.10   # IP de exemplo (faixa reservada p/ documentação, RFC 5737)
      ansible_user: deploy
```

## Playbook

```yaml
# playbook.yml
---
- name: provisiona o pacote web básico
  hosts: web01
  become: true   # a maioria dos módulos de pacote precisa de root -- "become"
                 # é o jeito do Ansible de dizer "rode isso com sudo".

  tasks:
    - name: instala o nginx
      ansible.builtin.apt:
        name: nginx
        state: present      # "present": instala se não tiver instalado, e para
                             # por aí -- não força upgrade pra última versão.
                             # Pra isso existe "state: latest", que é outra
                             # decisão (reprodutibilidade vs. sempre-atualizado).
        update_cache: true   # equivalente a rodar "apt update" antes -- sem
                             # isso, um pacote novo no repositório pode não ser
                             # encontrado se o cache local do apt estiver velho.
```

## Por que isso é idempotente

Rodar esse playbook duas vezes seguidas não é um erro — é o
comportamento esperado. Na primeira execução, o nginx não está
instalado, e o Ansible reporta a task como `changed`. Na segunda
execução, o nginx já está lá, e a mesma task reporta `ok` (nada foi
alterado):

```
PLAY [provisiona o pacote web básico] *****************************

TASK [instala o nginx] *********************************************
changed: [web01]              # primeira execução

TASK [instala o nginx] *********************************************
ok: [web01]                   # segunda execução -- já estava instalado
```

O módulo `apt` é quem garante isso — ele primeiro verifica o estado
atual do pacote, e só age se o estado atual divergir do que foi
pedido. A grande maioria dos módulos built-in do Ansible segue esse
mesmo contrato (verificar antes de agir); é esse contrato que permite
rodar o mesmo playbook repetidamente sem medo.

## Próximo passo

Esse exemplo só sabe falar com um host. No real, já temos mais de um
papel (controller, compute) que precisam de pacotes diferentes — isso
é o exemplo 2.
