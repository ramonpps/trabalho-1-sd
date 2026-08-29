# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Servidor RPyC que oferece os servicos usados em todas as questoes do trabalho.

Como executar (sem argumentos, como pede o enunciado):
    python servidor.py
"""

import statistics
import time

import rpyc
from rpyc.utils.server import ThreadedServer

PORTA = 18861


class MyService(rpyc.Service):

    def __init__(self):
        # Guarda o tempo gasto pelo servidor em cada chamada de soma_vetor,
        # para calcularmos a media e o desvio padrao no fim da bateria de testes.
        self.tempos_servidor = []

    def on_connect(self, conn):
        # Executado quando uma conexao e iniciada
        print("\n[servidor] Conexao estabelecida.")

    def on_disconnect(self, conn):
        # Executado quando uma conexao e finalizada
        print("[servidor] Conexao finalizada.")

    # ------------------------------------------------------------------
    # Questoes 1 e 2: metodo e atributo expostos do template do enunciado
    # ------------------------------------------------------------------
    def exposed_get_answer(self):        # este e um metodo exposto
        return 42

    exposed_the_real_answer_though = 43  # este e um atributo exposto

    # ------------------------------------------------------------------
    # Questao 3: metodo SEM o prefixo exposed_, ou seja, acessivel apenas
    # localmente. E ele que provoca o erro no cliente da Questao 3.
    # ------------------------------------------------------------------
    def get_question(self):              # este metodo nao e exposto
        return "Qual e a cor do cavalo branco de Napoleao?"

    # OBS.: a versao corrigida deste metodo (com o prefixo exposed_) esta em
    # servidor_q3_corrigido.py, para que aqui a Questao 3 continue reproduzindo
    # o erro de acesso.

    # ------------------------------------------------------------------
    # Questao 4 em diante: procedimento remoto que soma os elementos do vetor
    # enviado pelo cliente e devolve o resultado.
    # ------------------------------------------------------------------
    def exposed_soma_vetor(self, vetor):
        # Medicao do tempo de execucao do procedimento NO SERVIDOR,
        # conforme as instrucoes do enunciado.
        start = time.time()
        soma = sum(vetor)
        end = time.time()

        tempo = end - start

        self.tempos_servidor.append(tempo)
        print("[servidor] Soma calculada: {} | tempo desta chamada: {:.6f} s".format(soma, tempo))
        return soma

    def exposed_ultimo_tempo(self):
        """Devolve ao cliente o tempo que o servidor gastou na ultima chamada."""
        if not self.tempos_servidor:
            return None
        return self.tempos_servidor[-1]

    def exposed_get_stats(self):
        """Media e desvio padrao dos tempos medidos no servidor."""
        n_chamadas = len(self.tempos_servidor)
        if n_chamadas == 0:
            return {"chamadas": 0, "media": None, "desvio": None}

        media = statistics.mean(self.tempos_servidor)
        desvio = statistics.stdev(self.tempos_servidor) if n_chamadas > 1 else 0.0

        print("\n[servidor] --- Estatisticas ---")
        print("[servidor] Numero de chamadas : {}".format(n_chamadas))
        print("[servidor] Tempo medio        : {:.6f} s".format(media))
        print("[servidor] Desvio padrao      : {:.6f} s".format(desvio))

        return {"chamadas": n_chamadas, "media": media, "desvio": desvio}

    def exposed_reset_stats(self):
        """Limpa as estatisticas antes de comecar uma nova bateria de testes."""
        self.tempos_servidor = []
        return "Estatisticas do servidor foram limpas."


if __name__ == "__main__":
    print("Servidor RPyC iniciado na porta {}. Pressione Ctrl+C para encerrar.".format(PORTA))
    t = ThreadedServer(MyService, port=PORTA)
    t.start()
