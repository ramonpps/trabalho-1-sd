# Trabalho Prático 1: RPC — Sistemas Distribuídos (UFF)

Grupo: Gabriel Gomes Gonçalves · Pedro Corrêa Umpierre Henriques · Ramon Pedro Pereira Santos

Relatório final: `Trabalho1_RPC_SD.docx` (gerado por `gera_relatorio.py`).

---

## 1. O que já está pronto

- Todo o código (servidor e clientes) implementado e testado.
- Respostas das **Questões 1, 3, 4, 5, 7, 8** completas, com saídas reais de terminal.
- **Tabela 1** (localhost) preenchida com 30 execuções reais medidas nesta máquina.

## 2. O que falta (só vocês podem fazer — precisa de duas máquinas)

Tudo que falta está **destacado em amarelo** dentro do `.docx`. É a parte de rede:

| Onde | O que fazer |
|---|---|
| Seção 2.2 — Máquina B | Preencher SO, processador, RAM, versão do Python e do RPyC da segunda máquina |
| Seção 2.3 | Trocar `«IP_DO_SERVIDOR_NA_VPN»` pelo IP real (edite `IP_SERVIDOR` em `gera_relatorio.py`) |
| Seção 2.4 (b) e (c) | Confirmar/ajustar os problemas descritos conforme o que de fato aconteceu |
| Seção 2.5 | Total de execuções em rede (entra sozinho depois da bateria) |
| Questão 2 | Salvar a saída do cliente em `resultados/saidas/q2_cliente_rede.txt` |
| Questões 6, 7, 9, 10 e Tabela 2 | Rodar a bateria em rede — o relatório se preenche sozinho |

**Depois de rodar tudo, é só executar `python gera_relatorio.py` de novo.**

---

## 3. Instalação

Nas **duas** máquinas:

```
pip install rpyc
pip install python-docx      # só na máquina que vai gerar o relatório
```

---

## 4. Cenário 1 — mesma máquina (já feito, mas dá para repetir)

Abra dois terminais na pasta `codigo`.

**Terminal 1 (servidor):**
```
python servidor.py
```

**Terminal 2 (cliente):**
```
python cliente_q1_q2.py localhost     # Questão 1
python cliente_q3.py localhost        # Questão 3 (erro de acesso)
python cliente_soma.py localhost      # Questão 4 — pergunta n e nº de execuções
```

Para a Questão 3 mostrar o método funcionando, pare o `servidor.py` (Ctrl+C), suba a versão
corrigida e rode o cliente de novo:
```
python servidor_q3_corrigido.py
python cliente_q3.py localhost
```

**Bateria completa (gera a Tabela 1):**
```
python roda_baterias.py localhost localhost
```
Roda n = 100, 1.000 e 10.000, 10 vezes cada, e grava em
`resultados/resultados_localhost.csv`. Leva uns 3 minutos.

---

## 5. Cenário 2 — máquinas diferentes (o que falta fazer)

### 5.1 Ligar as duas máquinas pela VPN

1. Baixe o **Radmin VPN** (https://www.radmin-vpn.com/) e instale nas duas máquinas.
2. Em uma delas: *Rede* → *Criar rede* → escolha um nome e uma senha.
3. Na outra: *Rede* → *Entrar em rede* → mesmo nome e senha.
4. As duas passam a aparecer na lista, cada uma com um IP da faixa `26.x.x.x`.
   **Anote o IP da máquina que vai rodar o servidor.**

### 5.2 Liberar a porta no firewall da máquina servidora

Terminal (PowerShell ou cmd) **como administrador**:
```
netsh advfirewall firewall add rule name="RPyC 18861" dir=in action=allow protocol=TCP localport=18861
```

Para testar se a porta está acessível, na máquina cliente:
```
Test-NetConnection <IP_DO_SERVIDOR> -Port 18861
```
Tem que aparecer `TcpTestSucceeded : True`. Se der `False`, o problema é firewall ou VPN —
não adianta rodar o Python ainda.

### 5.3 Rodar

**Na máquina servidora:**
```
python servidor.py
```

**Na máquina cliente** (troque `26.x.x.x` pelo IP anotado):

```
# Questão 2 — salve a saída em arquivo para entrar no relatório automaticamente
python cliente_q1_q2.py 26.x.x.x > ..\resultados\saidas\q2_cliente_rede.txt

# Bateria completa — gera a Tabela 2
python roda_baterias.py 26.x.x.x rede
```

> **Atenção ao tempo.** Pelo que medimos em localhost, o custo é de ~n idas e voltas.
> Em rede cada ida e volta é muito mais cara, então **a bateria com n = 10.000 pode levar
> vários minutos por execução** (no trabalho da turma anterior deu ~4 minutos por execução,
> ou seja ~40 minutos só para o n = 10.000). Deixe rodando e não desligue a VPN no meio.
> O `sync_request_timeout` já está em 600 s no `cliente_soma.py`; se ainda assim der
> `result expired`, aumente esse valor no topo do arquivo.

Se alguma execução falhar, o CSV fica com menos linhas para aquele n — sem problema, o
gerador calcula a média com o que existir. Só lembrem de registrar isso no relatório.

### 5.4 Copiar o CSV e gerar o relatório

O arquivo `resultados/resultados_rede.csv` é gravado na **máquina cliente**. Copie-o para a
pasta `resultados/` da máquina onde está o relatório, ajuste `IP_SERVIDOR` no topo de
`gera_relatorio.py` e rode:

```
python gera_relatorio.py
```

O `.docx` sai com as Questões 6, 9 e 10, a Tabela 2 e as tabelas detalhadas preenchidas, e
os destaques amarelos correspondentes somem sozinhos.

---

## 6. Estrutura dos arquivos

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
    ├── resultados_localhost.csv    30 execuções medidas (Tabela 1)
    ├── resultados_rede.csv         vazio — preencher com a bateria em rede
    └── saidas/                     saídas de terminal usadas como evidência
```

## 7. Conferindo se está tudo funcionando

```
cd codigo
python testes_automatizados.py
```

O script sobe o servidor sozinho, confere que `get_answer()` devolve 42, que
`the_real_answer_though` vale 43, que `get_question` realmente não é acessível remotamente e
que a soma remota bate com n(n−1)/2 para vários valores de n. Todos os testes devem passar.
