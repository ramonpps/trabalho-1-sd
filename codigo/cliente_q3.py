# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Cliente da Questao 3. O programa do enunciado tenta imprimir conn.get_question.
Aqui reproduzimos essa tentativa e tambem as demais tentativas que fizemos ate
chegar na forma correta de acessar o metodo.

    python cliente_q3.py localhost
"""

import sys

import rpyc

if len(sys.argv) < 2:
    exit("Usage {} SERVER".format(sys.argv[0]))

server = sys.argv[1]

conn = rpyc.connect(server, 18861)


def tentativa(descricao, funcao):
    print("\n{}".format(descricao))
    try:
        print("  -> {}".format(funcao()))
    except Exception as erro:
        # Quando o erro vem do servidor, o RPyC anexa a pilha de chamadas remota
        # a mensagem. Aqui imprimimos so a primeira linha, para a saida ficar
        # legivel; a mensagem completa esta em q3_traceback_completo.txt.
        mensagem = str(erro).splitlines()[0]
        print("  -> {}: {}".format(type(erro).__name__, mensagem))


# Tentativa 1 - exatamente o codigo do enunciado. get_question e um metodo do
# servico, e nao do objeto de conexao, entao nem chega a ser uma chamada remota.
tentativa("Tentativa 1: print(conn.get_question)",
          lambda: conn.get_question)

# Tentativa 2 - agora no lugar certo (conn.root), mas o metodo nao foi exposto
# pelo servidor, entao o RPyC nega o acesso.
tentativa("Tentativa 2: print(conn.root.get_question)",
          lambda: conn.root.get_question)

# Tentativa 3 - usando o nome exposto, mas sem os parenteses: nao executamos o
# metodo, so imprimimos a referencia remota (netref) para ele.
tentativa("Tentativa 3: print(conn.root.exposed_get_question)",
          lambda: conn.root.exposed_get_question)

# Tentativa 4 - forma correta: acessa o metodo exposto e o executa.
tentativa("Tentativa 4: print(conn.root.exposed_get_question())",
          lambda: conn.root.exposed_get_question())

conn.close()
