# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Cliente da Questao 4 em diante. Cria um vetor de n posicoes com elementos
variando de 0 a n-1, chama o procedimento remoto que soma esses elementos e
imprime o valor da soma, medindo o tempo de execucao.

Modo interativo (pergunta n e o numero de execucoes):
    python cliente_soma.py localhost

Modo direto (usado pelo roda_baterias.py):
    python cliente_soma.py localhost 10000 10 ../resultados/resultados_localhost.csv localhost
"""

import csv
import os
import statistics
import sys
import time

import rpyc

PORTA = 18861
# O timeout padrao do RPyC (30 s) nao e suficiente para n = 10000 em rede:
# a chamada estourava com o erro "result expired". Por isso aumentamos.
TIMEOUT = 600


def roda_bateria(server, n, execucoes, arquivo_csv=None, cenario="localhost"):
    """Executa 'execucoes' vezes a soma remota de um vetor de n posicoes."""

    print("\nCriando um vetor com {} posicoes...".format(n))
    vetor = list(range(n))

    print("Conectando ao servidor em {}...".format(server))
    conn = rpyc.connect(server, PORTA, config={"sync_request_timeout": TIMEOUT})
    print("Conexao bem-sucedida.")

    tempos_cliente = []
    tempos_servidor = []

    try:
        # Zera as estatisticas do servidor antes de comecar esta bateria
        conn.root.reset_stats()

        for i in range(execucoes):
            print("\n--- Execucao {} de {} (n = {}) ---".format(i + 1, execucoes, n))

            # Medicao do tempo para obter o resultado NO CLIENTE
            start = time.time()
            soma = conn.root.soma_vetor(vetor)
            end = time.time()

            tempo_cliente = end - start
            tempo_servidor = conn.root.ultimo_tempo()

            tempos_cliente.append(tempo_cliente)
            tempos_servidor.append(tempo_servidor)

            print("Soma retornada: {}".format(soma))
            print("Tempo no CLIENTE : {:.6f} s".format(tempo_cliente))
            print("Tempo no SERVIDOR: {:.6f} s".format(tempo_servidor))

            # Conferencia: a soma de 0 + 1 + ... + (n-1) vale n*(n-1)/2
            esperado = n * (n - 1) // 2
            if soma != esperado:
                print("ATENCAO: soma incorreta! Esperado {}.".format(esperado))

        stats_servidor = conn.root.get_stats()
        print("\nEstatisticas informadas pelo servidor: {} chamadas, "
              "media {:.6f} s".format(stats_servidor["chamadas"], stats_servidor["media"]))

    finally:
        conn.close()
        print("\nConexao com o servidor foi fechada.")

    resumo(n, tempos_cliente, tempos_servidor)

    if arquivo_csv:
        grava_csv(arquivo_csv, cenario, n, tempos_cliente, tempos_servidor)
        print("Resultados gravados em {}".format(arquivo_csv))

    return tempos_cliente, tempos_servidor


def resumo(n, tempos_cliente, tempos_servidor):
    print("\n--- Resultados para n = {} ({} execucoes) ---".format(n, len(tempos_cliente)))
    for nome, tempos in (("CLIENTE", tempos_cliente), ("SERVIDOR", tempos_servidor)):
        media = statistics.mean(tempos)
        desvio = statistics.stdev(tempos) if len(tempos) > 1 else 0.0
        print("Tempo medio no {:8s}: {:.6f} s  (desvio padrao: {:.6f} s)".format(nome, media, desvio))


def grava_csv(arquivo_csv, cenario, n, tempos_cliente, tempos_servidor):
    pasta = os.path.dirname(os.path.abspath(arquivo_csv))
    if pasta and not os.path.isdir(pasta):
        os.makedirs(pasta)

    novo = not os.path.exists(arquivo_csv)
    with open(arquivo_csv, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if novo:
            writer.writerow(["cenario", "n", "execucao", "tempo_cliente", "tempo_servidor"])
        for i, (tc, ts) in enumerate(zip(tempos_cliente, tempos_servidor), start=1):
            writer.writerow([cenario, n, i, "{:.6f}".format(tc), "{:.6f}".format(ts)])


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("Usage {} SERVER [n] [execucoes] [arquivo_csv] [cenario]".format(sys.argv[0]))

    server = sys.argv[1]

    if len(sys.argv) >= 4:
        n = int(sys.argv[2])
        execucoes = int(sys.argv[3])
        arquivo_csv = sys.argv[4] if len(sys.argv) > 4 else None
        cenario = sys.argv[5] if len(sys.argv) > 5 else "localhost"
    else:
        try:
            n = int(input("Digite o numero de posicoes do vetor (n): "))
            execucoes = int(input("Digite o numero de vezes que o teste deve ser executado: "))
        except ValueError:
            sys.exit("Entrada invalida. Digite um numero inteiro.")
        arquivo_csv = None
        cenario = "localhost"

    try:
        roda_bateria(server, n, execucoes, arquivo_csv, cenario)
    except ConnectionRefusedError:
        print("Erro: conexao recusada. Verifique se o servidor esta em execucao em {}.".format(server))
    except Exception as erro:
        print("Ocorreu um erro inesperado: {}: {}".format(type(erro).__name__, erro))
