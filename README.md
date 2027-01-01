# temPRO

## [⬇ DOWNLOAD (source zip, needs Python 3)](https://github.com/gazzire/TEMpro/archive/refs/heads/main.zip)

There is no EXE or APK yet.

**How much you really earn per hour, client by client.**

English by default, with a visible **Português** button.

You press start when work begins and finish when it ends, entering what
you received. At the end of the month it shows, for each client, hours
worked, money received and your real price per hour, flagging in red
every client below your target: the client who gives you loss disguised
as work.

Run it with `python3 tempo.py` and open http://localhost:8767.
No dependencies, free and local, your data stays with you.
The goal is an EXE on the computer and an app on Android and iPhone.

**On the screen:** start, pause and finish; Flag 2 adds 50% to the rate; manual entry
with an optional estimate and a warning when you go over it; a warning after 4 hours
running. A clock that is running is lost if you close or reload the page.

**By address:** `/api/export.csv` (all entries), `/api/invoice` (text summary by
client) and `/api/month` (received this month and last month).

**Warning:** the program answers the whole local network and asks for no password.
Anyone on the same Wi-Fi can read, add and delete records. Use it only on a network
you trust.

Records are saved in `tempo-dados.json`, next to the program (or in the file named
by `TEMPRO_DADOS`).

Tests use a temporary file, not your records. Close TEMpro first, because the test
uses the same port: `python3 -m unittest discover testes`

---

# temPRO

**Quanto você realmente ganha por hora, cliente por cliente.**

Você aperta quando começa e quando termina cada trabalho, lançando quanto
recebeu. No fim do mês ele mostra, por cliente, horas trabalhadas, valor
recebido e seu preço real por hora, marcando em vermelho quem está abaixo
da sua meta: o cliente que te dá prejuízo disfarçado de serviço.

**Na tela:** começar, pausar e encerrar; a Bandeira 2 soma 50% ao valor; lançamento
manual com estimativa e aviso quando passa dela; aviso depois de 4 horas rodando.
Se fechar ou recarregar a página, o relógio em andamento se perde.

**Pelo endereço:** `/api/export.csv` (todos os lançamentos), `/api/invoice` (resumo
em texto por cliente) e `/api/month` (recebido neste mês e no anterior).

**Atenção:** o programa responde para toda a rede local e não pede senha. Quem
estiver no mesmo Wi-Fi pode ler, lançar e apagar registros.
