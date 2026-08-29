# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Versao corrigida do servidor para a Questao 3. A unica mudanca em relacao ao
servidor.py e expor o metodo get_question, acrescentando o prefixo exposed_.
Com isso o cliente passa a conseguir chama-lo remotamente.

Pare o servidor.py antes de rodar este (os dois usam a porta 18861):
    python servidor_q3_corrigido.py
"""

from rpyc.utils.server import ThreadedServer

from servidor import PORTA, MyService


class MyServiceCorrigido(MyService):

    # Antes:  def get_question(self):          -> acessivel apenas localmente
    # Agora:  def exposed_get_question(self):  -> acessivel remotamente
    def exposed_get_question(self):
        return "Qual e a cor do cavalo branco de Napoleao?"


if __name__ == "__main__":
    print("Servidor RPyC (versao corrigida da Questao 3) na porta {}.".format(PORTA))
    t = ThreadedServer(MyServiceCorrigido, port=PORTA)
    t.start()
