# fisa-lucrari

Open jobs for one installer. Stages are Apel, Teren, Ofertă, Dosar, Montaj, Gata.

```bash
PYTHONPATH=src python -m fisa_lucrari init --db lucrari.sqlite
PYTHONPATH=src python -m fisa_lucrari add --db lucrari.sqlite --name Popescu --phone 07xx --stage Apel --note "cere CI"
PYTHONPATH=src python -m fisa_lucrari list --db lucrari.sqlite
PYTHONPATH=src python -m fisa_lucrari move --db lucrari.sqlite --id 1 --stage Dosar
```

The database file is the whole deployment. Copy it, or start a new one per firm.

Stdlib only. Python 3.11+. No account, no server.

```bash
PYTHONPATH=src python -m fisa_lucrari examples/sample.json
PYTHONPATH=src python -m unittest discover -s tests
```

Edit `config/default.json` for the firm. Do not fork the logic for each client.

Screening numbers only. Not a stamped design and not the AFM guide.

## Suită

https://github.com/martinuke0/fisa-apel
https://github.com/martinuke0/fisa-oferta
https://github.com/martinuke0/fisa-baterie
https://github.com/martinuke0/fisa-dosar
https://github.com/martinuke0/fisa-compat
https://github.com/martinuke0/fisa-teren
https://github.com/martinuke0/fisa-an
https://github.com/martinuke0/fisa-mesaj
https://github.com/martinuke0/fisa-service
https://github.com/martinuke0/fisa-lucrari
