# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Testes automatizados usados por nos para conferir o servidor antes de rodar as
baterias de medicao. Nao faz parte das questoes do trabalho.

    python testes_automatizados.py
"""

import os
import subprocess
import sys
import time

import rpyc

PORTA = 18861
falhas = []


def verifica(descricao, condicao):
    if condicao:
        print("  [OK]    {}".format(descricao))
    else:
        print("  [FALHA] {}".format(descricao))
        falhas.append(descricao)


def main():
    aqui = os.path.dirname(os.path.abspath(__file__))
    servidor = subprocess.Popen([sys.executable, os.path.join(aqui, "servidor.py")],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        # Espera o servidor subir
        conn = None
        for _ in range(30):
            try:
                conn = rpyc.connect("localhost", PORTA, config={"sync_request_timeout": 600})
                break
            except ConnectionRefusedError:
                time.sleep(0.3)
        if conn is None:
            print("Nao foi possivel conectar ao servidor.")
            return 1

        print("\nQuestoes 1 e 2 - metodo e atributo expostos")
        verifica("conn.root.get_answer() == 42", conn.root.get_answer() == 42)
        verifica("conn.root.the_real_answer_though == 43", conn.root.the_real_answer_though == 43)

        print("\nQuestao 3 - metodo nao exposto")
        try:
            conn.root.get_question
            verifica("conn.root.get_question levanta AttributeError", False)
        except AttributeError:
            verifica("conn.root.get_question levanta AttributeError", True)
        try:
            conn.root.exposed_get_question
            verifica("exposed_get_question nao existe no servidor.py", False)
        except AttributeError:
            verifica("exposed_get_question nao existe no servidor.py", True)

        print("\nQuestao 4 - soma remota do vetor")
        for n in [0, 1, 100, 1000]:
            esperado = n * (n - 1) // 2
            verifica("soma de list(range({})) == {}".format(n, esperado),
                     conn.root.soma_vetor(list(range(n))) == esperado)

        print("\nEstatisticas do servidor")
        stats = conn.root.get_stats()
        verifica("servidor registrou 4 chamadas", stats["chamadas"] == 4)
        conn.root.reset_stats()
        verifica("reset_stats zera o contador", conn.root.get_stats()["chamadas"] == 0)

        conn.close()
    finally:
        servidor.terminate()
        servidor.wait()

    print("\n" + "-" * 50)
    if falhas:
        print("{} teste(s) falharam.".format(len(falhas)))
        return 1
    print("Todos os testes passaram.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
