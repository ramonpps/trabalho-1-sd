# Trabalho Prático 1: RPC — Sistemas Distribuídos (UFF)

Grupo: Gabriel Gomes Gonçalves · Pedro Corrêa Umpierre Henriques · Ramon Pedro Pereira Santos

**Arquivo a entregar: `Trabalho1_RPC_SD.docx`** — está completo, com as 10 questões
respondidas e as duas tabelas preenchidas com medições reais.

---

## Resultados obtidos

| n | mesma máquina (s) | máquinas diferentes (s) | quantas vezes mais lento |
|---|---|---|---|
| 100 | 0,017665 | 0,810690 | 46× |
| 1.000 | 0,148573 | 7,998430 | 54× |
| 10.000 | 1,434581 | 73,265493 | 51× |

10 execuções por combinação (60 no total). Máquina A (servidor): Windows 11, Intel Core Ultra
5 125H, 16 GB, Python 3.10.9, RPyC 6.0.2. Máquina B (cliente na rede): Windows 11, 16 GB DDR4,
Python 3.10.0, RPyC 6.0.2. Conexão pela VPN do Radmin, IP do servidor `26.80.26.112`.

---

## Como rodar

Instalação (nas duas máquinas): `pip install rpyc`
(e `pip install python-docx` só na máquina que gera o relatório).

### Mesma máquina

Dois terminais na pasta `codigo`:

```
# terminal 1
python servidor.py

# terminal 2
python cliente_q1_q2.py localhost     # Questão 1
python cliente_q3.py localhost        # Questão 3 (erro de acesso)
python cliente_soma.py localhost      # Questão 4 — pergunta n e nº de execuções
python roda_baterias.py localhost localhost   # bateria completa (Tabela 1)
```

Para a Questão 3 mostrar o método funcionando, pare o `servidor.py` (Ctrl+C) e suba a versão
corrigida antes de rodar o cliente de novo:

```
python servidor_q3_corrigido.py
python cliente_q3.py localhost
```

### Máquinas diferentes

1. Radmin VPN instalado nas duas máquinas, ambas na mesma rede virtual.
2. Porta liberada no firewall da máquina servidora (terminal como administrador):
   ```
   netsh advfirewall firewall add rule name="RPyC 18861" dir=in action=allow protocol=TCP localport=18861
   ```
3. Servidor: `python servidor.py`
4. Cliente:
   ```
   python cliente_q1_q2.py 26.80.26.112          # Questão 2
   python roda_baterias.py 26.80.26.112 rede     # bateria completa (Tabela 2)
   ```

O `sync_request_timeout` está em 600 s no `cliente_soma.py` — necessário porque o padrão do
RPyC é 30 s e cada execução com n = 10.000 em rede levou ~73 s.

### Regerar o relatório

```
python gera_relatorio.py
```

Lê `resultados/resultados_localhost.csv` e `resultados/resultados_rede.csv` e reconstrói o
`.docx` inteiro (tabelas, médias, desvios e os números citados no texto). Se refizerem alguma
medição, é só rodar de novo.

### Conferir se está tudo funcionando

```
cd codigo
python testes_automatizados.py
```

Sobe o servidor sozinho e confere que `get_answer()` devolve 42, que
`the_real_answer_though` vale 43, que `get_question` realmente não é acessível remotamente e
que a soma remota bate com n(n−1)/2. Todos passando.

---

## Estrutura

```
trabalho 1/
├── Trabalho 1-RPC.pdf              enunciado
├── Trabalho1_RPC_SD.docx           relatório final (entregar este)
├── gera_relatorio.py               monta o .docx a partir dos CSVs
├── README.md                       este arquivo
├── codigo/
│   ├── servidor.py                 servidor RPyC (todas as questões)
│   ├── servidor_q3_corrigido.py    versão com exposed_get_question (Questão 3)
│   ├── cliente_q1_q2.py            cliente do enunciado (Questões 1 e 2)
│   ├── cliente_q3.py               as 4 tentativas de acesso (Questão 3)
│   ├── cliente_soma.py             cliente da soma do vetor (Questão 4 em diante)
│   ├── roda_baterias.py            roda n={100,1000,10000} x 10 e grava o CSV
│   └── testes_automatizados.py     confere o servidor antes de medir
└── resultados/
    ├── resultados_localhost.csv    30 execuções (Tabela 1)
    ├── resultados_rede.csv         30 execuções (Tabela 2)
    └── saidas/                     saídas de terminal usadas como evidência
```
