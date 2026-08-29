# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Cliente das Questoes 1 e 2. E exatamente o programa do enunciado: conecta no
servidor e executa algumas instrucoes remotamente.

Questao 1 (mesma maquina):     python cliente_q1_q2.py localhost
Questao 2 (maquinas distintas): python cliente_q1_q2.py <ip_ou_nome_do_servidor>
"""

import sys

import rpyc

if len(sys.argv) < 2:
    exit("Usage {} SERVER".format(sys.argv[0]))

server = sys.argv[1]

conn = rpyc.connect(server, 18861)

print(conn.root)
print(conn.root.get_answer())
print(conn.root.the_real_answer_though)
