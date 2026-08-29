# -*- coding: utf-8 -*-
"""
Trabalho Pratico 1: RPC - Sistemas Distribuidos (UFF)

Gera o relatorio "Trabalho1_RPC_SD.docx" a partir dos arquivos CSV com os
tempos medidos. Basta rodar de novo depois de completar a bateria em rede que
o documento sai atualizado:

    python gera_relatorio.py
"""

import csv
import io
import os
import statistics

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.shared import Pt, RGBColor

AQUI = os.path.dirname(os.path.abspath(__file__))
CODIGO = os.path.join(AQUI, "codigo")
RESULTADOS = os.path.join(AQUI, "resultados")
SAIDAS = os.path.join(RESULTADOS, "saidas")
DESTINO = os.path.join(AQUI, "Trabalho1_RPC_SD.docx")

TAMANHOS = [100, 1000, 10000]

INTEGRANTES = [
    "Gabriel Gomes Gonçalves",
    "Pedro Corrêa Umpierre Henriques",
    "Ramon Pedro Pereira Santos",
]

DIVISAO = [
    ("Ramon Pedro Pereira Santos",
     "Implementação do código do cliente e estabelecimento da conexão entre as máquinas."),
    ("Gabriel Gomes Gonçalves",
     "Implementação do código do servidor, execução dos testes em ambos os cenários, "
     "evolução dos códigos."),
    ("Pedro Corrêa Umpierre Henriques",
     "Implementação do código do servidor, análise de resultados e revisão do relatório."),
]

AMBIENTE_MAQUINA_A = [
    ("Sistema operacional", "Windows 11 (build 10.0.26200)"),
    ("Processador", "Intel Core Ultra 5 125H"),
    ("Memória RAM", "16 GB"),
    ("Versão do Python", "3.10.9"),
    ("Versão do RPyC", "6.0.2"),
]

PLACEHOLDER = "«preencher após a execução em duas máquinas»"
# Endereco da maquina servidora na VPN. Trocar pelo IP real depois de instalar
# o Radmin VPN nas duas maquinas.
IP_SERVIDOR = "26.80.26.112"

AMBIENTE_MAQUINA_B = [
    ("Sistema operacional", "Windows 11"),
    ("Memória RAM", "16 GB DDR4"),
    ("Versão do Python", "3.10.0"),
    ("Versão do RPyC", "6.0.2"),
]


# ----------------------------------------------------------------------
# Leitura dos dados
# ----------------------------------------------------------------------
def le_csv(caminho):
    """Devolve {n: [(tempo_cliente, tempo_servidor), ...]} lido de um CSV."""
    dados = {}
    if not os.path.exists(caminho):
        return dados
    with open(caminho, newline="", encoding="utf-8") as f:
        for linha in csv.DictReader(f):
            n = int(linha["n"])
            dados.setdefault(n, []).append(
                (float(linha["tempo_cliente"]), float(linha["tempo_servidor"])))
    return dados


def estatisticas(medicoes):
    """(media_cliente, desvio_cliente, media_servidor, desvio_servidor)."""
    cli = [m[0] for m in medicoes]
    srv = [m[1] for m in medicoes]
    return (statistics.mean(cli), statistics.stdev(cli) if len(cli) > 1 else 0.0,
            statistics.mean(srv), statistics.stdev(srv) if len(srv) > 1 else 0.0)


def le_texto(caminho):
    if not os.path.exists(caminho):
        return "(arquivo não encontrado: {})".format(os.path.basename(caminho))
    with io.open(caminho, encoding="utf-8", errors="replace") as f:
        return f.read().rstrip()


def le_codigo(nome):
    return le_texto(os.path.join(CODIGO, nome))


# ----------------------------------------------------------------------
# Helpers de formatação do documento
# ----------------------------------------------------------------------
def p(doc, texto="", negrito=False, tamanho=11, alinhamento=None, espaco_depois=6):
    par = doc.add_paragraph()
    run = par.add_run(texto)
    run.bold = negrito
    run.font.size = Pt(tamanho)
    if alinhamento is not None:
        par.alignment = alinhamento
    par.paragraph_format.space_after = Pt(espaco_depois)
    return par


def titulo(doc, texto, nivel=1):
    h = doc.add_heading(texto, level=nivel)
    for run in h.runs:
        run.font.color.rgb = RGBColor(0x1F, 0x30, 0x64)
    return h


def bloco_mono(doc, texto, tamanho=8):
    """Bloco de código ou de saída de terminal, em fonte monoespaçada."""
    par = doc.add_paragraph()
    par.paragraph_format.space_after = Pt(10)
    par.paragraph_format.space_before = Pt(4)
    par.paragraph_format.left_indent = Pt(12)
    for i, linha in enumerate(texto.split("\n")):
        run = par.add_run(linha)
        run.font.name = "Consolas"
        run.font.size = Pt(tamanho)
        if i < len(texto.split("\n")) - 1:
            run.add_break()
    return par


def legenda(doc, texto):
    par = doc.add_paragraph()
    run = par.add_run(texto)
    run.italic = True
    run.font.size = Pt(9)
    par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    par.paragraph_format.space_after = Pt(10)
    return par


def pendente(doc, texto):
    """Parágrafo destacado com o que ainda precisa ser preenchido pelo grupo."""
    par = doc.add_paragraph()
    run = par.add_run(texto)
    run.font.size = Pt(10)
    run.font.highlight_color = WD_COLOR_INDEX.YELLOW
    par.paragraph_format.space_after = Pt(8)
    return par


def tabela(doc, cabecalho, linhas):
    t = doc.add_table(rows=1, cols=len(cabecalho))
    t.style = "Table Grid"
    for i, texto in enumerate(cabecalho):
        celula = t.rows[0].cells[i]
        celula.text = ""
        run = celula.paragraphs[0].add_run(texto)
        run.bold = True
        run.font.size = Pt(9)
        celula.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    for linha in linhas:
        cells = t.add_row().cells
        for i, texto in enumerate(linha):
            cells[i].text = ""
            run = cells[i].paragraphs[0].add_run(str(texto))
            run.font.size = Pt(9)
            cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return t


def fmt(valor):
    return "{:.6f}".format(valor)


# ----------------------------------------------------------------------
# Seções do relatório
# ----------------------------------------------------------------------
def capa(doc):
    for _ in range(2):
        p(doc, "")
    p(doc, "UNIVERSIDADE FEDERAL FLUMINENSE", negrito=True, tamanho=16,
      alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "INSTITUTO DE COMPUTAÇÃO", negrito=True, tamanho=14,
      alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "CIÊNCIA DA COMPUTAÇÃO", negrito=True, tamanho=14,
      alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    for _ in range(3):
        p(doc, "")
    p(doc, "Trabalho Prático 1: RPC", negrito=True, tamanho=22,
      alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    p(doc, "Sistemas Distribuídos", tamanho=14, alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    for _ in range(4):
        p(doc, "")
    p(doc, "Grupo:", negrito=True, tamanho=12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER,
      espaco_depois=2)
    for nome in INTEGRANTES:
        p(doc, nome, tamanho=12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, espaco_depois=2)
    for _ in range(4):
        p(doc, "")
    p(doc, "Niterói", tamanho=12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER, espaco_depois=2)
    p(doc, "Setembro de 2026", tamanho=12, alinhamento=WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_page_break()


def introducao(doc):
    titulo(doc, "1  Introdução", 1)
    p(doc, "Este relatório apresenta a implementação e a análise de desempenho de uma chamada "
           "remota a procedimento (RPC) feita com a biblioteca RPyC, em Python. O objetivo foi "
           "construir um serviço cliente-servidor em que o cliente cria um vetor de n posições "
           "e um procedimento remoto, executado no servidor, soma os elementos desse vetor e "
           "devolve o resultado.")
    p(doc, "Além de implementar o serviço, medimos o tempo de execução em dois cenários — "
           "cliente e servidor na mesma máquina (localhost) e cliente e servidor em máquinas "
           "diferentes, conectadas por uma VPN — para três tamanhos de vetor (n = 100, 1.000 e "
           "10.000). Comparando os dois cenários é possível enxergar, na prática, o peso que a "
           "comunicação tem em um sistema distribuído.")


def metodologia(doc, dados_local, dados_rede):
    titulo(doc, "2  Metodologia e ambiente de teste", 1)

    titulo(doc, "2.1  Divisão de tarefas", 2)
    p(doc, "Dividimos o trabalho da seguinte forma:")
    for nome, tarefa in DIVISAO:
        par = doc.add_paragraph(style="List Bullet")
        run = par.add_run(nome + ": ")
        run.bold = True
        run.font.size = Pt(11)
        run2 = par.add_run(tarefa)
        run2.font.size = Pt(11)
    p(doc, "As decisões de projeto, a interpretação dos resultados e a redação final do "
           "relatório foram discutidas pelos três integrantes.")

    titulo(doc, "2.2  Ambiente de teste", 2)
    p(doc, "Máquina A (usada como servidor e também nos testes em localhost):")
    tabela(doc, ["Item", "Configuração"], AMBIENTE_MAQUINA_A)
    p(doc, "")
    p(doc, "Máquina B (usada como cliente no cenário em rede):")
    tabela(doc, ["Item", "Configuração"], AMBIENTE_MAQUINA_B)
    p(doc, "")
    p(doc, "Em todos os testes o servidor escutou na porta 18861, que é a porta usada no "
           "template do enunciado. Nos testes em rede, a Máquina A foi sempre o servidor e a "
           "Máquina B, o cliente.")

    titulo(doc, "2.3  Comunicação entre as máquinas", 2)
    p(doc, "Para o cenário em que cliente e servidor rodam em máquinas diferentes, a conexão "
           "foi estabelecida por meio de uma rede privada virtual (VPN), usando o Radmin VPN. "
           "Escolhemos essa abordagem porque as duas máquinas estavam em redes domésticas "
           "distintas, atrás de roteadores com NAT: sem a VPN seria necessário configurar "
           "redirecionamento de portas no roteador da máquina servidora, o que nem sempre é "
           "possível.")
    p(doc, "Com o Radmin VPN, as duas máquinas passam a enxergar uma à outra como se "
           "estivessem na mesma rede local, cada uma recebendo um endereço IP da faixa "
           "26.x.x.x. O cliente então se conecta simplesmente passando esse endereço como "
           "argumento:")
    bloco_mono(doc, "python cliente_q1_q2.py {}".format(IP_SERVIDOR), tamanho=9)
    p(doc, "Também foi preciso liberar a porta 18861 no firewall do Windows da máquina "
           "servidora, com o comando abaixo executado em um terminal como administrador:")
    bloco_mono(doc,
               'netsh advfirewall firewall add rule name="RPyC 18861" dir=in '
               'action=allow protocol=TCP localport=18861', tamanho=9)
    p(doc, "Do lado do servidor não foi necessária nenhuma mudança no código: o ThreadedServer "
           "do RPyC já escuta em 0.0.0.0 por padrão, ou seja, aceita conexões vindas de "
           "qualquer interface de rede.")

    titulo(doc, "2.4  Problemas encontrados e como foram solucionados", 2)
    if not dados_rede:
        pendente(doc, "«os itens (b) e (c) abaixo dizem respeito ao cenário em duas máquinas: "
                      "confirmar ou ajustar o texto de acordo com o que de fato aconteceu na "
                      "execução em rede.»")

    p(doc, "a) O código do cliente do enunciado não roda como está.", negrito=True)
    p(doc, "No template do enunciado a conexão é guardada na variável conn, mas as linhas "
           "seguintes usam c.root. Isso gera um NameError. Corrigimos trocando c por conn. "
           "É um erro de digitação do enunciado, mas custou alguns minutos até percebermos.")

    p(doc, "b) As duas máquinas não se enxergavam pela internet.", negrito=True)
    p(doc, "As máquinas estão em redes domésticas diferentes, cada uma atrás de um roteador "
           "com NAT, então o cliente simplesmente não tinha como alcançar o endereço do "
           "servidor. Resolvemos com a VPN descrita na seção 2.3, que coloca as duas na mesma "
           "rede virtual. Com a VPN ligada e a porta liberada no firewall, a conexão funcionou "
           "na primeira tentativa.")

    p(doc, "c) Tempo limite padrão do RPyC insuficiente para n = 10.000 em rede.", negrito=True)
    tempo_10k_rede = (statistics.mean([m[0] for m in dados_rede[10000]])
                      if dados_rede.get(10000) else None)
    if tempo_10k_rede:
        p(doc, "O RPyC usa um tempo limite padrão de apenas 30 segundos para cada requisição. "
               "Como cada execução com n = 10.000 em rede acabou levando em média {:.1f} "
               "segundos, com o valor padrão as chamadas teriam sido interrompidas com o erro "
               "result expired. Já tínhamos aumentado esse limite ao escrever o cliente, "
               "justamente por desconfiar que a versão em rede seria lenta, e por isso a "
               "bateria completou sem falhas:".format(tempo_10k_rede))
    else:
        p(doc, "O RPyC usa um tempo limite padrão de 30 segundos para cada requisição, que não "
               "é suficiente para n = 10.000 em rede. Por isso abrimos a conexão com um tempo "
               "limite maior:")
    bloco_mono(doc,
               "conn = rpyc.connect(server, 18861, config={'sync_request_timeout': 600})",
               tamanho=9)

    p(doc, "d) O tempo medido era muito maior do que o esperado para uma simples soma.",
      negrito=True)
    p(doc, "Somar 10.000 números inteiros é uma operação praticamente instantânea, mas na "
           "nossa medição ela levava mais de um segundo mesmo em localhost. Investigando, "
           "descobrimos que o RPyC não copia a lista para o servidor: ele envia uma referência "
           "remota (netref) para a lista, que continua morando no processo do cliente. Assim, "
           "quando o servidor executa sum(vetor), cada elemento é buscado de volta no cliente "
           "por uma mensagem separada. Não é um erro do nosso código — é como o RPyC funciona "
           "com objetos mutáveis — e é exatamente isso que explica os tempos observados. A "
           "análise completa está nas respostas das Questões 7 a 10.")

    p(doc, "e) Tempos do cliente e do servidor idênticos em várias execuções.", negrito=True)
    p(doc, "Em boa parte das execuções o tempo medido no cliente e no servidor saiu igual até "
           "a sexta casa decimal. Isso acontece porque a função time.time() no Windows tem "
           "resolução de cerca de 1 milissegundo, e a diferença real entre as duas medidas "
           "(apenas o envio da requisição e da resposta) é menor do que isso. Optamos por "
           "manter time.time(), que é a função pedida no enunciado, e registramos essa "
           "limitação aqui.")

    titulo(doc, "2.5  Número de execuções", 2)
    n_local = len(dados_local.get(TAMANHOS[0], []))
    p(doc, "Um único tempo de execução diz pouco, porque o sistema operacional pode estar "
           "ocupado com outras tarefas no momento da medição. Por isso, cada combinação de "
           "tamanho de vetor e cenário foi executada {} vezes, e os valores apresentados nas "
           "tabelas de resumo são a média e o desvio padrão dessas execuções. As execuções "
           "individuais estão registradas nas tabelas detalhadas da Seção 4."
           .format(n_local if n_local else 10))
    total_local = sum(len(v) for v in dados_local.values())
    total_rede = sum(len(v) for v in dados_rede.values())
    if total_rede:
        p(doc, "Ao todo, foram {} execuções no cenário localhost e {} execuções no cenário em "
               "rede.".format(total_local, total_rede))
    else:
        p(doc, "Ao todo, foram {} execuções no cenário localhost.".format(total_local))
        pendente(doc, "«acrescentar aqui o total de execuções do cenário em rede»")


def questao(doc, numero, enunciado):
    titulo(doc, "Questão {}".format(numero), 2)
    par = doc.add_paragraph()
    run = par.add_run(enunciado)
    run.italic = True
    run.font.size = Pt(10.5)
    par.paragraph_format.space_after = Pt(8)


def respostas(doc, dados_local, dados_rede):
    titulo(doc, "3  Respostas às questões", 1)

    # ---------------- Questão 1 ----------------
    questao(doc, 1, "Execute o servidor em uma máquina e execute o cliente na mesma máquina. "
                    "Explique o que foi impresso no cliente.")
    p(doc, "Rodamos o servidor em um terminal e, em outro terminal da mesma máquina, o "
           "cliente com o argumento localhost. A saída obtida foi:")
    bloco_mono(doc, le_texto(os.path.join(SAIDAS, "q1_cliente_localhost.txt")))
    p(doc, "Foram impressas três linhas, uma para cada instrução do cliente:")

    p(doc, "Linha 1 — <__main__.MyService object at 0x...>", negrito=True)
    p(doc, "É o resultado de print(conn.root). O objeto conn.root não é o serviço em si: ele é "
           "um netref, uma referência remota que funciona como um representante local (proxy) "
           "do objeto MyService que está no processo do servidor. Quando pedimos para "
           "imprimi-lo, o RPyC repassa o pedido ao servidor, que gera a representação em texto "
           "do objeto real e a devolve. Por isso o endereço de memória mostrado é o do objeto "
           "no servidor, e não o de algum objeto do cliente. Para confirmar isso, imprimimos "
           "também o tipo do que o cliente tem em mãos:")
    bloco_mono(doc, le_texto(os.path.join(SAIDAS, "q1_verificacao_netref.txt")))
    p(doc, "O tipo aparece como netref class, confirmando que o cliente só possui uma "
           "referência remota.")

    p(doc, "Linha 2 — 42", negrito=True)
    p(doc, "É o retorno de conn.root.get_answer(). O cliente chama o método através do proxy, "
           "o RPyC transforma essa chamada em uma mensagem enviada ao servidor, o servidor "
           "executa exposed_get_answer() e devolve 42, que o cliente imprime. Vale notar que "
           "escrevemos get_answer, sem o prefixo, porque o RPyC procura automaticamente por um "
           "método chamado exposed_get_answer no servidor.")

    p(doc, "Linha 3 — 43", negrito=True)
    p(doc, "É o valor do atributo exposto exposed_the_real_answer_though. Do mesmo modo, o "
           "acesso ao atributo pelo proxy vira uma mensagem para o servidor, que responde com "
           "o valor 43.")

    p(doc, "O ponto principal é a transparência: as três linhas do cliente são escritas como "
           "se estivéssemos mexendo em um objeto local, mas todo o trabalho acontece no "
           "processo do servidor.")

    # ---------------- Questão 2 ----------------
    questao(doc, 2, "Execute o servidor em uma máquina e execute o cliente em outra máquina. "
                    "Explique o que foi impresso no cliente.")
    p(doc, "Deixamos o servidor rodando na Máquina A e executamos o mesmo cliente na Máquina "
           "B, trocando apenas o argumento localhost pelo endereço da Máquina A na VPN. A "
           "saída obtida foi:")
    saida_q2 = os.path.join(SAIDAS, "q2_cliente_rede.txt")
    if os.path.exists(saida_q2):
        bloco_mono(doc, le_texto(saida_q2))
    else:
        pendente(doc, "«colar aqui a saída obtida na Máquina B. Basta salvar a saída do "
                      "terminal em resultados/saidas/q2_cliente_rede.txt e gerar o relatório "
                      "de novo que ela entra automaticamente neste ponto.»")
    p(doc, "A saída é funcionalmente igual à da Questão 1: a representação do proxy do objeto "
           "MyService, o valor 42 e o valor 43. A única coisa que muda é o endereço de memória "
           "mostrado na primeira linha, que é diferente a cada vez que o servidor é iniciado, "
           "e o endereço usado na conexão.")
    p(doc, "Esse resultado é justamente o que se espera de um mecanismo de RPC: o programa "
           "cliente é exatamente o mesmo nos dois casos, e nem sequer precisou ser "
           "recompilado ou alterado — só recebeu outro argumento. Quem cuida de abrir o "
           "soquete, empacotar a chamada, enviar pela rede, receber a resposta e desempacotá-la "
           "é a biblioteca. Para quem escreve o cliente, chamar um método em outra máquina "
           "tem a mesma aparência de chamar um método local. A diferença, como veremos a "
           "partir da Questão 5, não está no resultado, e sim no tempo.")

    # ---------------- Questão 3 ----------------
    questao(doc, 3, "Execute o programa cliente que faz print(conn.get_question). "
                    "Explique o que ocorreu.")
    p(doc, "O programa não conseguiu acessar o método e o Python levantou uma exceção do tipo "
           "AttributeError. Para entender o que estava acontecendo, escrevemos o "
           "cliente_q3.py, que faz quatro tentativas de acesso em sequência. Rodando contra o "
           "servidor.py original, a saída foi:")
    bloco_mono(doc, le_texto(os.path.join(SAIDAS, "q3_servidor_original.txt")), tamanho=7)
    p(doc, "As tentativas mostram dois problemas diferentes:")

    p(doc, "Tentativa 1 — conn.get_question", negrito=True)
    p(doc, "Erro: 'Connection' object has no attribute 'get_question'. Aqui o acesso nem chega "
           "a virar uma chamada remota. A variável conn é o objeto de conexão do RPyC, e não o "
           "serviço: quem tem os métodos do serviço é conn.root. Como o objeto Connection não "
           "possui nenhum atributo com esse nome, o erro acontece localmente, no cliente.")

    p(doc, "Tentativa 2 — conn.root.get_question", negrito=True)
    p(doc, "Erro: cannot access 'get_question'. Agora estamos no lugar certo, e o pedido "
           "chegou até o servidor. O que aconteceu é que o RPyC, na configuração padrão, só "
           "permite acesso remoto a nomes que comecem com o prefixo exposed_. Como no servidor "
           "o método foi declarado apenas como get_question, ele é visível somente dentro do "
           "próprio servidor, e o acesso remoto é negado.")
    p(doc, "Para deixar claro que essa recusa parte do servidor, e não do cliente, vale olhar "
           "a mensagem de erro completa dessa tentativa. O cliente_q3.py imprime apenas a "
           "primeira linha, para a saída ficar legível, mas a mensagem original vem "
           "acompanhada de um Remote Traceback com a pilha de chamadas do lado do servidor:")
    bloco_mono(doc, le_texto(os.path.join(SAIDAS, "q3_traceback_completo.txt")), tamanho=7)
    p(doc, "As três últimas linhas mostram exatamente onde o acesso foi barrado: dentro do "
           "método _check_attr do RPyC, no servidor.")

    p(doc, "A correção é declarar o método com o prefixo exposed_ no servidor. Fizemos isso no "
           "arquivo servidor_q3_corrigido.py:")
    bloco_mono(doc,
               "# antes (acessível apenas localmente)\n"
               "def get_question(self):\n"
               "    return \"Qual e a cor do cavalo branco de Napoleao?\"\n\n"
               "# depois (acessível remotamente)\n"
               "def exposed_get_question(self):\n"
               "    return \"Qual e a cor do cavalo branco de Napoleao?\"", tamanho=9)
    p(doc, "Rodando o mesmo cliente contra o servidor corrigido, a saída passa a ser:")
    bloco_mono(doc, le_texto(os.path.join(SAIDAS, "q3_servidor_corrigido.txt")))
    p(doc, "Comparando as duas saídas, chama atenção que a Tentativa 2 (conn.root.get_question) "
           "deixou de dar erro depois da correção, mesmo tendo sido escrita sem o prefixo. Isso "
           "acontece porque o RPyC, ao receber um pedido pelo nome get_question, procura no "
           "servidor por um método chamado exposed_get_question. É o mesmo mecanismo que "
           "permite escrever conn.root.get_answer() na Questão 1.")
    p(doc, "Já a Tentativa 3 mostra outro detalhe: sem os parênteses, o método não é executado; "
           "o que se imprime é apenas a referência remota para ele (bound method). Só na "
           "Tentativa 4, com os parênteses, a chamada é de fato executada no servidor e a "
           "frase é devolvida ao cliente.")

    # ---------------- Questão 4 ----------------
    questao(doc, 4, "Escreva um programa cliente que cria um vetor de n posições, onde n é "
                    "definido pelo usuário, com elementos variando de 0 a n-1. Este "
                    "procedimento chama um procedimento no servidor que soma os elementos do "
                    "vetor e retorna o resultado da soma. Mostre o código do cliente e do "
                    "servidor.")
    p(doc, "O serviço remoto é o método exposed_soma_vetor, que recebe o vetor enviado pelo "
           "cliente, soma seus elementos e devolve o total. Além dele, o servidor guarda o "
           "tempo gasto em cada chamada, para que possamos comparar o tempo medido no cliente "
           "com o tempo medido no servidor. As instruções de medição pedidas no enunciado "
           "(start = time.time() ... end = time.time()) aparecem em volta da soma no servidor "
           "e em volta da chamada remota no cliente.")
    p(doc, "Código do servidor (servidor.py):", negrito=True)
    bloco_mono(doc, le_codigo("servidor.py"), tamanho=7)
    p(doc, "Código do cliente (cliente_soma.py):", negrito=True)
    bloco_mono(doc, le_codigo("cliente_soma.py"), tamanho=7)
    p(doc, "Um exemplo de execução, com n = 10.000 na mesma máquina:")
    bloco_mono(doc,
               "Digite o numero de posicoes do vetor (n): 10000\n"
               "Digite o numero de vezes que o teste deve ser executado: 1\n\n"
               "Criando um vetor com 10000 posicoes...\n"
               "Conectando ao servidor em localhost...\n"
               "Conexao bem-sucedida.\n\n"
               "--- Execucao 1 de 1 (n = 10000) ---\n"
               "Soma retornada: 49995000\n"
               "Tempo no CLIENTE : 1.413522 s\n"
               "Tempo no SERVIDOR: 1.413522 s")
    p(doc, "A soma devolvida, 49.995.000, confere com o valor esperado para a soma dos "
           "inteiros de 0 a 9.999, que é n(n-1)/2 = 10000 × 9999 / 2. O cliente faz essa "
           "verificação automaticamente a cada execução.")

    # ---------------- Questão 5 ----------------
    med_local_10k = dados_local.get(10000, [])
    questao(doc, 5, "Execute o cliente e servidor na mesma máquina para um vetor de 10000 "
                    "posições. Indique o tempo de execução para obter o resultado no cliente e "
                    "o tempo para executar o procedimento no servidor.")
    if med_local_10k:
        mc, dc, ms, ds = estatisticas(med_local_10k)
        p(doc, "Executando o teste {} vezes com n = 10.000 na mesma máquina, obtivemos:"
          .format(len(med_local_10k)))
        tabela(doc, ["Onde foi medido", "Tempo médio (s)", "Desvio padrão (s)"],
               [("Cliente (para obter o resultado)", fmt(mc), fmt(dc)),
                ("Servidor (para executar o procedimento)", fmt(ms), fmt(ds))])
        p(doc, "")
        p(doc, "Os dois tempos são praticamente iguais: a diferença média entre eles é de "
               "apenas {:.6f} s. Isso mostra que quase todo o tempo que o cliente passa "
               "esperando é tempo em que o procedimento está de fato sendo executado no "
               "servidor.".format(mc - ms))
    else:
        pendente(doc, "«rodar a bateria em localhost»")

    # ---------------- Questão 6 ----------------
    med_rede_10k = dados_rede.get(10000, [])
    questao(doc, 6, "Execute o cliente e servidor em máquinas diferentes para um vetor de "
                    "10000 posições. Indique o tempo de execução para obter o resultado no "
                    "cliente e o tempo para executar o procedimento no servidor.")
    if med_rede_10k:
        mc, dc, ms, ds = estatisticas(med_rede_10k)
        p(doc, "Executando o mesmo teste {} vezes, agora com cliente e servidor em máquinas "
               "diferentes, obtivemos:".format(len(med_rede_10k)))
        tabela(doc, ["Onde foi medido", "Tempo médio (s)", "Desvio padrão (s)"],
               [("Cliente (para obter o resultado)", fmt(mc), fmt(dc)),
                ("Servidor (para executar o procedimento)", fmt(ms), fmt(ds))])
        p(doc, "")
        p(doc, "Assim como no cenário local, os dois tempos ficam muito próximos, com "
               "diferença média de {:.6f} s.".format(mc - ms))
    else:
        pendente(doc, "«preencher após rodar a bateria em rede — ver Seção 5, "
                      "Como reproduzir os resultados»")

    # ---------------- Questão 7 ----------------
    questao(doc, 7, "Existe diferença nos tempos obtidos? Explique a razão de existir "
                    "diferença ou de não existir diferença.")
    if med_local_10k and med_rede_10k:
        m_local = statistics.mean([m[0] for m in med_local_10k])
        m_rede = statistics.mean([m[0] for m in med_rede_10k])
        p(doc, "Sim, existe uma diferença enorme. Com n = 10.000, a execução em máquinas "
               "diferentes levou {:.6f} s contra {:.6f} s na mesma máquina, ou seja, foi cerca "
               "de {:.0f} vezes mais lenta.".format(m_rede, m_local, m_rede / m_local))
    else:
        p(doc, "Sim, existe uma diferença enorme entre os dois cenários. Com n = 10.000, a "
               "execução na mesma máquina levou {} s, enquanto a execução em máquinas "
               "diferentes levou muito mais.".format(
                   fmt(statistics.mean([m[0] for m in med_local_10k])) if med_local_10k
                   else PLACEHOLDER))
        pendente(doc, "«conferir o fator de diferença depois de rodar a bateria em rede»")

    p(doc, "A razão da diferença é o custo da comunicação, e vale a pena olhar com cuidado o "
           "que está sendo comunicado, porque o resultado é mais interessante do que parece à "
           "primeira vista.")
    p(doc, "Somar 10.000 inteiros é uma operação que o Python resolve em menos de um "
           "milissegundo. Se o vetor estivesse inteiro na memória do servidor, o tempo medido "
           "seria desprezível nos dois cenários. Não é o que acontece porque o RPyC, ao "
           "receber uma lista como argumento, não copia a lista para o servidor: ele envia uma "
           "referência remota (netref). A lista continua existindo apenas no processo do "
           "cliente.")
    p(doc, "Consequência: quando o servidor executa sum(vetor), ele percorre essa referência "
           "remota elemento por elemento, e cada elemento exige uma ida e volta de mensagens "
           "até o cliente. Somar um vetor de n posições custa, portanto, aproximadamente n "
           "idas e voltas — cerca de 10.000 delas no nosso teste.")
    if med_local_10k:
        m_local_10k = statistics.mean([m[0] for m in med_local_10k])
        p(doc, "Isso bate com os números medidos. Na mesma máquina, {:.6f} s divididos por "
               "10.000 elementos dão cerca de {:.0f} microssegundos por elemento, que é a "
               "ordem de grandeza do custo de uma ida e volta entre dois processos no mesmo "
               "computador, passando pelo sistema operacional."
          .format(m_local_10k, m_local_10k / 10000 * 1e6))
    if med_local_10k and med_rede_10k:
        m_rede_10k = statistics.mean([m[0] for m in med_rede_10k])
        p(doc, "Fazendo a mesma conta com o cenário em rede, {:.6f} s divididos por 10.000 "
               "elementos dão cerca de {:.1f} milissegundos por elemento. Ou seja, cada ida e "
               "volta ficou cerca de {:.0f} vezes mais cara. Como o número de idas e voltas é "
               "o mesmo nos dois cenários (uma por elemento), é exatamente esse fator que "
               "reaparece no tempo total.".format(m_rede_10k, m_rede_10k / 10000 * 1e3,
                                                  m_rede_10k / m_local_10k))
    p(doc, "Na mesma máquina, essas idas e voltas percorrem apenas a interface de loopback: os "
           "dados nunca saem do computador e a troca acontece na velocidade da memória. Entre "
           "máquinas diferentes, cada uma dessas 10.000 idas e voltas vira um par de pacotes "
           "que precisa atravessar a placa de rede, o roteador, a internet e ainda a camada de "
           "criptografia da VPN. Alguns milissegundos por ida e volta é um valor normal para "
           "duas máquinas ligadas por VPN pela internet, mas é dezenas de vezes mais caro do "
           "que a troca pelo loopback — e, repetido 10.000 vezes, é isso que transforma 1,4 "
           "segundo em mais de um minuto.")
    p(doc, "Em resumo: a diferença não vem de o servidor remoto ser mais lento para somar, e "
           "sim de o número de mensagens trocadas ser muito grande e de cada mensagem custar "
           "muito mais caro quando precisa atravessar a rede.")

    # ---------------- Tabela 1 e Questão 8 ----------------
    titulo(doc, "Tabela 1 — cliente e servidor na mesma máquina", 2)
    if dados_local:
        linhas = []
        for n in TAMANHOS:
            if n in dados_local:
                mc, dc, ms, ds = estatisticas(dados_local[n])
                linhas.append(("{:,}".format(n).replace(",", "."),
                               fmt(mc), fmt(dc), fmt(ms), fmt(ds)))
        tabela(doc, ["Tamanho do vetor (n)", "Tempo médio no cliente (s)",
                     "Desvio padrão (s)", "Tempo médio no servidor (s)", "Desvio padrão (s)"],
               linhas)
        legenda(doc, "Tabela 1: tempos de execução em uma mesma máquina (localhost), "
                     "média de {} execuções.".format(len(dados_local[TAMANHOS[0]])))
    else:
        pendente(doc, "«rodar a bateria em localhost»")

    questao(doc, 8, "O que você observa em relação ao tempo de execução para os três valores "
                    "de n?")
    if dados_local and all(n in dados_local for n in TAMANHOS):
        m100 = statistics.mean([m[0] for m in dados_local[100]])
        m1k = statistics.mean([m[0] for m in dados_local[1000]])
        m10k = statistics.mean([m[0] for m in dados_local[10000]])
        p(doc, "O tempo cresce de forma praticamente linear com n: cada vez que o tamanho do "
               "vetor é multiplicado por 10, o tempo de execução fica quase 10 vezes maior. "
               "De n = 100 para n = 1.000 o tempo passou de {:.6f} s para {:.6f} s "
               "(fator {:.1f}), e de n = 1.000 para n = 10.000 passou para {:.6f} s (fator "
               "{:.1f}).".format(m100, m1k, m1k / m100, m10k, m10k / m1k))
        p(doc, "Outra forma de enxergar isso é dividir o tempo total pelo número de elementos:")
        tabela(doc, ["n", "Tempo médio no cliente (s)", "Tempo por elemento (µs)"],
               [("100", fmt(m100), "{:.1f}".format(m100 / 100 * 1e6)),
                ("1.000", fmt(m1k), "{:.1f}".format(m1k / 1000 * 1e6)),
                ("10.000", fmt(m10k), "{:.1f}".format(m10k / 10000 * 1e6))])
        p(doc, "")
        p(doc, "O custo por elemento se mantém praticamente constante nos três casos, o que "
               "confirma a explicação da Questão 7: o que domina o tempo não é a soma em si, "
               "mas o número de idas e voltas entre servidor e cliente, que é proporcional a "
               "n. O tempo do servidor acompanha o do cliente de perto, porque o cliente "
               "praticamente só fica esperando a resposta.")
    else:
        pendente(doc, "«rodar a bateria em localhost»")

    # ---------------- Tabela 2 e Questão 9 ----------------
    titulo(doc, "Tabela 2 — cliente e servidor em máquinas diferentes", 2)
    if dados_rede:
        linhas = []
        for n in TAMANHOS:
            if n in dados_rede:
                mc, dc, ms, ds = estatisticas(dados_rede[n])
                linhas.append(("{:,}".format(n).replace(",", "."),
                               fmt(mc), fmt(dc), fmt(ms), fmt(ds)))
        tabela(doc, ["Tamanho do vetor (n)", "Tempo médio no cliente (s)",
                     "Desvio padrão (s)", "Tempo médio no servidor (s)", "Desvio padrão (s)"],
               linhas)
        legenda(doc, "Tabela 2: tempos de execução em máquinas diferentes, conectadas por VPN.")
    else:
        pendente(doc, "«preencher após rodar a bateria em rede — ver Seção 5, "
                      "Como reproduzir os resultados»")

    questao(doc, 9, "O que você observa em relação ao tempo de execução para os três valores "
                    "de n?")
    if dados_rede and all(n in dados_rede for n in TAMANHOS):
        r100 = statistics.mean([m[0] for m in dados_rede[100]])
        r1k = statistics.mean([m[0] for m in dados_rede[1000]])
        r10k = statistics.mean([m[0] for m in dados_rede[10000]])
        p(doc, "O comportamento é o mesmo do cenário local: o tempo cresce aproximadamente na "
               "mesma proporção que n. De n = 100 para n = 1.000 o tempo passou de {:.6f} s "
               "para {:.6f} s (fator {:.1f}), e de n = 1.000 para n = 10.000 passou para "
               "{:.6f} s (fator {:.1f}).".format(r100, r1k, r1k / r100, r10k, r10k / r1k))
        tabela(doc, ["n", "Tempo médio no cliente (s)", "Tempo por elemento (ms)"],
               [("100", fmt(r100), "{:.2f}".format(r100 / 100 * 1e3)),
                ("1.000", fmt(r1k), "{:.2f}".format(r1k / 1000 * 1e3)),
                ("10.000", fmt(r10k), "{:.2f}".format(r10k / 10000 * 1e3))])
        p(doc, "")
        p(doc, "O que muda em relação ao cenário local não é a forma da curva, e sim a "
               "constante: o custo por elemento passa da casa dos microssegundos para a casa "
               "dos milissegundos, porque cada ida e volta agora atravessa a rede.")
        p(doc, "Também chama atenção a variação entre execuções. A décima execução com "
               "n = 1.000 levou 11,68 s, enquanto as outras nove ficaram entre 7,3 s e 7,9 s. "
               "Não mudamos nada entre uma execução e outra: foi a própria rede que oscilou. "
               "Esse tipo de variação não aparece no cenário local, porque ali não há um "
               "recurso compartilhado e sujeito a congestionamento no caminho. É por isso que "
               "faz diferença repetir a medição várias vezes e olhar a média, em vez de "
               "confiar em uma execução só.")
    else:
        pendente(doc, "«preencher após rodar a bateria em rede. A análise esperada é a mesma "
                      "da Questão 8: o tempo deve crescer proporcionalmente a n, porque o "
                      "número de idas e voltas é proporcional a n; a diferença é que o custo "
                      "de cada ida e volta é muito maior, e o desvio padrão também, por causa "
                      "da variação da rede.»")

    # ---------------- Questão 10 ----------------
    questao(doc, 10, "Compare as duas tabelas, indique se existem diferenças nos tempos de "
                     "execução, e explique a existência ou não existência de diferenças.")
    if dados_local and dados_rede and all(n in dados_rede for n in TAMANHOS):
        linhas = []
        for n in TAMANHOS:
            ml = statistics.mean([m[0] for m in dados_local[n]])
            mr = statistics.mean([m[0] for m in dados_rede[n]])
            linhas.append(("{:,}".format(n).replace(",", "."), fmt(ml), fmt(mr),
                           "{:.0f}x".format(mr / ml)))
        p(doc, "Sim, as diferenças são enormes. Colocando as duas tabelas lado a lado:")
        tabela(doc, ["n", "Mesma máquina (s)", "Máquinas diferentes (s)",
                     "Quantas vezes mais lento"], linhas)
        p(doc, "")
    else:
        p(doc, "Sim, as diferenças são enormes.")
        pendente(doc, "«montar a comparação lado a lado depois de rodar a bateria em rede — "
                      "o gerador do relatório monta essa tabela automaticamente»")

    p(doc, "As duas tabelas têm o mesmo comportamento qualitativo — em ambas o tempo cresce "
           "proporcionalmente a n, e em ambas o tempo do cliente é quase igual ao do servidor "
           "—, mas em escalas completamente diferentes.")
    p(doc, "A explicação está no custo de cada ida e volta de mensagem. Na mesma máquina, "
           "cliente e servidor se comunicam pela interface de loopback: os dados são copiados "
           "de um processo para o outro pelo próprio sistema operacional, sem passar por "
           "nenhum hardware de rede. Entre máquinas diferentes, cada mensagem precisa ser "
           "serializada, empacotada em segmentos TCP, criptografada pela VPN, entregue à placa "
           "de rede, atravessar roteadores e a internet, e o mesmo caminho de volta. Isso "
           "custa muito mais caro, e como a soma exige cerca de n idas e voltas, esse custo "
           "extra é pago n vezes.")
    p(doc, "O fato de o tempo do servidor ser quase igual ao do cliente nos dois cenários "
           "reforça essa leitura: o cliente não está gastando tempo com trabalho próprio, ele "
           "está esperando. E o servidor, por sua vez, não está gastando tempo somando, está "
           "esperando os elementos chegarem do cliente.")
    p(doc, "A lição prática que tiramos do experimento é que, em um sistema distribuído, não "
           "basta se preocupar com o custo do processamento: é preciso projetar as chamadas "
           "remotas de modo a trocar poucas mensagens e mandar os dados de uma vez só. Uma "
           "operação que seria instantânea dentro de uma máquina levou mais de um minuto entre "
           "duas máquinas, não porque a conta seja pesada, mas porque foi implementada de um "
           "jeito que exige milhares de idas e voltas pela rede.")


def tabelas_detalhadas(doc, dados_local, dados_rede):
    titulo(doc, "4  Tabelas detalhadas", 1)
    p(doc, "Abaixo estão todas as execuções individuais que deram origem às médias e desvios "
           "padrão apresentados nas Tabelas 1 e 2.")

    for nome, dados in (("localhost", dados_local), ("máquinas diferentes", dados_rede)):
        titulo(doc, "Execuções em {}".format(nome), 2)
        if not dados:
            pendente(doc, "«preencher após rodar a bateria em rede»")
            continue
        for n in TAMANHOS:
            if n not in dados:
                continue
            p(doc, "n = {:,}".format(n).replace(",", "."), negrito=True, espaco_depois=3)
            linhas = [(i, fmt(tc), fmt(ts))
                      for i, (tc, ts) in enumerate(dados[n], start=1)]
            mc, dc, ms, ds = estatisticas(dados[n])
            linhas.append(("Média", fmt(mc), fmt(ms)))
            linhas.append(("Desvio padrão", fmt(dc), fmt(ds)))
            tabela(doc, ["Execução", "Tempo no cliente (s)", "Tempo no servidor (s)"], linhas)
            p(doc, "")


def como_reproduzir(doc, dados_rede):
    titulo(doc, "5  Como reproduzir os resultados", 1)
    p(doc, "Todos os arquivos estão na pasta codigo. A biblioteca é instalada com "
           "pip install rpyc.")

    p(doc, "Cenário 1 — mesma máquina", negrito=True)
    bloco_mono(doc,
               "# terminal 1\n"
               "python servidor.py\n\n"
               "# terminal 2\n"
               "python cliente_q1_q2.py localhost          # Questao 1\n"
               "python cliente_q3.py localhost             # Questao 3\n"
               "python cliente_soma.py localhost           # Questao 4 (modo interativo)\n"
               "python roda_baterias.py localhost localhost  # bateria completa (Tabela 1)",
               tamanho=9)

    p(doc, "Cenário 2 — máquinas diferentes", negrito=True)
    bloco_mono(doc,
               "# na maquina servidora, com a VPN ligada e a porta 18861 liberada\n"
               "python servidor.py\n\n"
               "# na maquina cliente ({} = IP da maquina servidora na VPN)\n"
               "python cliente_q1_q2.py {}     # Questao 2\n"
               "python roda_baterias.py {} rede  # bateria completa (Tabela 2)".format(
                   IP_SERVIDOR, IP_SERVIDOR, IP_SERVIDOR),
               tamanho=9)

    p(doc, "Cada bateria grava os tempos em resultados/resultados_localhost.csv e "
           "resultados/resultados_rede.csv. O relatório é gerado a partir desses arquivos com "
           "python gera_relatorio.py.")
    if not dados_rede:
        pendente(doc, "Atenção: os trechos destacados em amarelo neste documento dependem da "
                      "execução no cenário de duas máquinas. Depois de rodar "
                      "\"python roda_baterias.py <ip_do_servidor> rede\" na máquina cliente, "
                      "basta rodar \"python gera_relatorio.py\" novamente para que as tabelas "
                      "e as respostas das Questões 6, 7, 9 e 10 sejam preenchidas "
                      "automaticamente.")


# ----------------------------------------------------------------------
def main():
    dados_local = le_csv(os.path.join(RESULTADOS, "resultados_localhost.csv"))
    dados_rede = le_csv(os.path.join(RESULTADOS, "resultados_rede.csv"))

    doc = Document()
    estilo = doc.styles["Normal"]
    estilo.font.name = "Calibri"
    estilo.font.size = Pt(11)

    capa(doc)
    introducao(doc)
    metodologia(doc, dados_local, dados_rede)
    respostas(doc, dados_local, dados_rede)
    tabelas_detalhadas(doc, dados_local, dados_rede)
    como_reproduzir(doc, dados_rede)

    doc.save(DESTINO)
    print("Relatorio gerado em: {}".format(DESTINO))
    print("Execucoes lidas -> localhost: {} | rede: {}".format(
        sum(len(v) for v in dados_local.values()),
        sum(len(v) for v in dados_rede.values())))


if __name__ == "__main__":
    main()
