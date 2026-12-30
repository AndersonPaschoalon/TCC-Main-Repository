# Exemplo 4 — template, handler, e o inventário como fonte única

Último conceito: gerar um arquivo de configuração a partir de um
template Jinja2, reiniciar o serviço só quando o conteúdo muda
(handler), e — o ponto central deste exemplo — de onde vem a lista de
nós que entra nesse template.

Serviço fictício: `clusterd`, um daemon fictício que precisa saber
quem é o nó central e quais são os nós de trabalho (qualquer
semelhança com `slurmctld`/`slurmd` é proposital — a diferença é que
aqui não existe munge, autenticação, nem GRES; é só o suficiente pra
mostrar o conceito de topologia).

## Duas formas de declarar os nós

**Abordagem A — lista separada, duplicando o inventário:**

```yaml
# group_vars/all.yml (abordagem A -- não é a que usamos)
clusterd_nodes:
  - name: node-fake-1
    slots: 8
  - name: node-fake-2
    slots: 8
```

Problema: `node-fake-1`/`node-fake-2` já existem como hosts no
inventário (`inventory.yml`, grupo `compute`). Essa lista descreve a
mesma coisa de novo, à mão. Nada impede que as duas descrições
divirjam — por exemplo, adicionar um terceiro host ao inventário e
esquecer de adicionar aqui também, deixando o `clusterd.conf` gerado
desatualizado sem nenhum erro aparente.

**Abordagem B — derivada do inventário (a que usamos):**

```yaml
# group_vars/all.yml
central_host: "{{ groups['controller'][0] }}"   # 1º (e único) host do grupo
                                                 # controller -- nunca um nome
                                                 # digitado à mão.
```

Sem lista de nós nenhuma em `group_vars` — o template (abaixo) lê
`groups['compute']` direto na hora de renderizar. Uma única fonte de
verdade: o inventário. É esta a abordagem que `infra/group_vars/all/main.yml`
usa de fato (`controller_host: "{{ groups['controller'][0] }}"`) e que
`infra/roles/slurm/templates/slurm.conf.j2` usa pra listar os nós de
compute.

## Template

```jinja
{# roles/clusterd-fake/templates/clusterd.conf.j2 #}
CentralHost={{ central_host }}
{% for h in groups['compute'] %}
Node={{ h }} Slots=8
{% endfor %}
```

Com o inventário do exemplo 2/3 (`ctl-fake` + `node-fake-1` +
`node-fake-2`), isso renderiza:

```
CentralHost=ctl-fake
Node=node-fake-1 Slots=8
Node=node-fake-2 Slots=8
```

Adicionar um terceiro host ao grupo `compute` do inventário já basta
— nada mais precisa ser tocado pra ele aparecer aqui.

## Task + handler

```yaml
# roles/clusterd-fake/tasks/main.yml
---
- name: gera clusterd.conf
  ansible.builtin.template:
    src: clusterd.conf.j2
    dest: /etc/clusterd.conf
  notify: reinicia clusterd   # só dispara o handler se o arquivo MUDOU --
                              # se o conteúdo gerado for idêntico ao que já
                              # está em /etc/clusterd.conf, nada é notificado.
```

```yaml
# roles/clusterd-fake/handlers/main.yml
---
- name: reinicia clusterd
  ansible.builtin.systemd:
    name: clusterd-fake
    state: restarted
```

Handlers só rodam **uma vez**, no fim do play, mesmo que várias tasks
o notifiquem — reiniciar o serviço uma vez só depois de todas as
mudanças de configuração do play, em vez de uma vez por task que
mexeu em algum arquivo.
