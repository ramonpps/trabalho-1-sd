# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Script auxiliar que roda a bateria completa de testes: n = {100, 1000, 10000},
10 execucoes de cada, gravando tudo em um arquivo CSV.

Na mesma maquina:
    python roda_baterias.py localhost localhost
Em maquinas diferentes (rode no cliente, com o servidor ja no ar na outra maquina):
    python roda_baterias.py <ip_do_servidor> rede
"""

import os
import sys

from cliente_soma import roda_bateria

TAMANHOS = [100, 1000, 10000]
EXECUCOES = 10

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit("Usage {} SERVER CENARIO   (CENARIO = localhost ou rede)".format(sys.argv[0]))

    server = sys.argv[1]
    cenario = sys.argv[2]

    pasta_resultados = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "resultados")
    arquivo_csv = os.path.join(pasta_resultados, "resultados_{}.csv".format(cenario))

    # Comeca do zero para nao misturar com uma bateria anterior
    if os.path.exists(arquivo_csv):
        os.remove(arquivo_csv)

    for n in TAMANHOS:
        print("\n" + "=" * 70)
        print("BATERIA: cenario = {} | n = {} | {} execucoes".format(cenario, n, EXECUCOES))
        print("=" * 70)
        roda_bateria(server, n, EXECUCOES, arquivo_csv, cenario)

    print("\nBateria completa. Resultados em {}".format(os.path.abspath(arquivo_csv)))
