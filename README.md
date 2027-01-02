![TEMpro](capa-tempro-animado.gif)

# temPRO

<a href="README.pt-BR.md"><img src="https://img.shields.io/badge/Ler%20em-Portugu%C3%AAs-2ea44f?style=for-the-badge" alt="Ler em Português"></a>

## [⬇ DOWNLOAD (source zip, needs Python 3)](https://github.com/gazzire/TEMpro/archive/refs/heads/main.zip)

There is no EXE or APK yet.

**How much you really earn per hour, client by client.**

The program opens in English, with a visible **Português** button.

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
running. A running or paused clock survives closing or reloading the page.

**By address:** `/api/export.csv` (all entries), `/api/invoice` (text summary by
client) and `/api/month` (received this month and last month).

**Access:** on the computer itself no password is asked. From the phone, open the
"Phone" address shown in the program window: it carries the access key. The traffic
is not encrypted, so use it on a network you trust.

Records are saved in `tempo-dados.json`, next to the program (or in the file named
by `TEMPRO_DADOS`).

Tests use a temporary file and a free port, so TEMpro can stay open:
`python3 -m unittest discover testes`
