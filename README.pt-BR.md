# temPRO

<a href="README.md"><img src="https://img.shields.io/badge/Read%20in-English-1f6feb?style=for-the-badge" alt="Read in English"></a>

## [⬇ BAIXAR (código em zip, precisa de Python 3)](https://github.com/gazzire/TEMpro/archive/refs/heads/main.zip)

Ainda não há EXE nem APK.

**Quanto você realmente ganha por hora, cliente por cliente.**

Você aperta quando começa e quando termina cada trabalho, lançando quanto
recebeu. No fim do mês ele mostra, por cliente, horas trabalhadas, valor
recebido e seu preço real por hora, marcando em vermelho quem está abaixo
da sua meta: o cliente que te dá prejuízo disfarçado de serviço.

**Na tela:** começar, pausar e encerrar; a Bandeira 2 soma 50% ao valor; lançamento
manual com estimativa e aviso quando passa dela; aviso depois de 4 horas rodando.
O relógio rodando ou pausado continua mesmo se fechar ou recarregar a página.

**Pelo endereço:** `/api/export.csv` (todos os lançamentos), `/api/invoice` (resumo
em texto por cliente) e `/api/month` (recebido neste mês e no anterior).

**Acesso:** no próprio computador não pede senha. No celular, abra o endereço
"Celular" que aparece na janela do programa: ele leva a chave de acesso. A conexão
não é criptografada, então use em rede de confiança.

Para abrir: `python3 tempo.py` e entre em http://localhost:8767. Sem dependências, grátis e local: os dados ficam com você. A meta é um EXE no computador e um aplicativo no Android e no iPhone.

Os registros ficam em `tempo-dados.json`, ao lado do programa (ou no arquivo indicado em `TEMPRO_DADOS`).

Os testes usam um arquivo temporário e uma porta livre, então o TEMpro pode ficar aberto:
`python3 -m unittest discover testes`
