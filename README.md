# fisa-lucrari

The open jobs of one installer, in a single JSON file you can copy, read, and back up.

## Pe scurt

Aici ții lucrările deschise, de la primul apel până la montajul gata.
Etapele sunt mereu aceleași: Apel, Teren, Ofertă, Dosar, Montaj, Gata.
Nu instalezi un server și nu ții o bază de date pornită.
Totul stă într-un fișier, jobs.json, pe care îl deschizi, îl copiezi și îl pui în backup.
Adaugi lucrarea, o muți de etapă când avansează, o ștergi când nu mai e cazul.
Dacă scrii o etapă care nu există, sau un număr care nu e în listă, programul se oprește și îți spune pe românește.
Fișierul cu lucrările firmei nu se urcă în git. Rămâne la tine.
Nu e o bază de date pentru că ai un singur fișier de copiat, citit și salvat, fără un serviciu de ținut în viață.

## Cum îl arăți

```bash
PYTHONPATH=src python3 -m fisa_lucrari init --file /tmp/fisa-lucrari-demo.json
PYTHONPATH=src python3 -m fisa_lucrari add --file /tmp/fisa-lucrari-demo.json --name Popescu --phone 07xx --stage Apel --note "cere CI"
PYTHONPATH=src python3 -m fisa_lucrari list --file /tmp/fisa-lucrari-demo.json
```

Îi dai un fișier temporar, nu `examples/jobs.json`: init, apoi Popescu, 07xx, Apel, nota „cere CI”.
Îți răspunde la add `{"id": 1}`; list îl arată pe Popescu, id 1, etapa Apel, nota „cere CI”.
Firma editează fișierul de lucrări și etapele: Apel, Teren, Ofertă, Dosar, Montaj, Gata.

## Problem

A small installer tracks jobs in their head, in WhatsApp, or in a spreadsheet nobody else can update. A database server is the wrong deploy: something has to stay running, and the file it writes is not something you open, read, and hand to the firm. When the laptop dies, the firm wants one file to copy back.

## What you get

Five commands over one JSON document. No account, no port, no process left behind after the command exits.

- `init` — create the file if it is missing. Does not wipe a file that already has jobs.
- `add` — new job. Prints `{"id": N}`.
- `list` — prints the jobs as a JSON array.
- `move` — change stage. Prints `{"id": N, "stage": "..."}`.
- `drop` — remove a job. Prints `{"id": N, "dropped": true}`.

Stages, in order, exactly: Apel, Teren, Ofertă, Dosar, Montaj, Gata.

## Run

From the repo root:

```bash
PYTHONPATH=src python3 -m fisa_lucrari init --file jobs.json
PYTHONPATH=src python3 -m fisa_lucrari add --file jobs.json --name Popescu --phone 07xx --stage Apel --note "cere CI"
PYTHONPATH=src python3 -m fisa_lucrari list --file jobs.json
PYTHONPATH=src python3 -m fisa_lucrari move --file jobs.json --id 1 --stage Dosar
PYTHONPATH=src python3 -m fisa_lucrari drop --file jobs.json --id 1
PYTHONPATH=src python3 -m unittest discover -s tests -v
make test
make run
```

`make run` lists `examples/jobs.json`. It does not create a live `jobs.json`.

`--file` may sit before or after the command. After install, the command is `fisa-lucrari`.

## Configure

There is no config file. The firm's data is the jobs file. The flag is `--file` (default `jobs.json`). The same path can come from the environment variable `JOBS_FILE`, which `--file` overrides. There is no `--db`.

A new file from `init` looks like this:

```json
{
  "version": 1,
  "jobs": []
}
```

A file with work in it looks like this:

```json
{
  "version": 1,
  "jobs": [
    {
      "id": 1,
      "name": "Popescu",
      "phone": "07xx",
      "stage": "Apel",
      "note": "cere CI",
      "updated_at": "2026-04-15T09:30:00+00:00"
    }
  ]
}
```

- `version` — `1` for this shape. A file with another version is refused, not guessed.
- `jobs` — the list, in insertion order. The next id is one higher than the largest id still in the file. The first job is 1.
- `id` — integer. `move` and `drop` take `--id`. A missing id exits 2.
- `name` — from `--name`. Required when you add.
- `phone` — from `--phone`. Optional, default empty.
- `stage` — one of Apel, Teren, Ofertă, Dosar, Montaj, Gata. `--stage` on `add` defaults to Apel. Any other text, including `Oferta` without the ă, exits 2.
- `note` — from `--note`. Optional, default empty.
- `updated_at` — ISO-8601 timestamp, written on `add` and `move`.

`list` prints only the `jobs` array, not the wrapper. If the file is missing, `list` prints `[]` and does not create it. `init` creates an empty file when it is missing and leaves an existing file alone. `add` creates the file if it is not there yet. `init` prints a short confirmation: the path, whether it created the file, and the stages.

Writes are atomic. The program writes a temporary file in the same directory, then replaces the real file. A crash in the middle does not leave a half-written `jobs.json` in place of the good one.

Why this is a JSON file and not a database server: one file to copy, read, and back up; no service to keep alive.

`jobs.json` is gitignored, and so is `*.sqlite`, so a firm's data is never committed. The sample you can commit is `examples/jobs.json`, not a live file in the repo root. Do not commit a live `jobs.json`.

## Example

`examples/jobs.json` is a sample, not live data:

```bash
PYTHONPATH=src python3 -m fisa_lucrari list --file examples/jobs.json
```

```json
[
  {
    "id": 1,
    "name": "Popescu",
    "phone": "07xx",
    "stage": "Dosar",
    "note": "cere CI",
    "updated_at": "2026-04-15T09:30:00+00:00"
  }
]
```

## Deploy

Deploying for a paying client needs a commercial license; evaluation and private edits are free. See LICENSE.

The deploy is the file. Copy it to a laptop, a stick, or a backup disk. Open it in any editor. Nothing has to stay running between commands.

### venv

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install .
mkdir -p data
fisa-lucrari init --file data/jobs.json
fisa-lucrari add --file data/jobs.json --name Popescu --phone 07xx --stage Apel --note "cere CI"
fisa-lucrari list --file data/jobs.json
```

Back up by copying `data/jobs.json`. That file is the whole list.

### Docker

The image is `python:3.12-slim`. The entrypoint is `fisa-lucrari`, so every argument after the image name is a subcommand. Mount a volume at `/data` and keep the jobs file at `/data/jobs.json`. Pass that path with `--file /data/jobs.json`, or set `JOBS_FILE=/data/jobs.json` and skip the flag.

```bash
docker build -t fisa-lucrari .
mkdir -p data
docker run --rm -v "$PWD/data:/data" fisa-lucrari init --file /data/jobs.json
docker run --rm -v "$PWD/data:/data" \
  fisa-lucrari add --file /data/jobs.json --name Popescu --phone 07xx --stage Apel --note "cere CI"
docker run --rm -v "$PWD/data:/data" fisa-lucrari list --file /data/jobs.json
docker run --rm -e JOBS_FILE=/data/jobs.json -v "$PWD/data:/data" fisa-lucrari move --id 1 --stage Dosar
```

The container does not store jobs in the image. On the host the file is `data/jobs.json`. Copy that file to back it up. One file. No database server to keep alive.

## Exit codes

- `0` — ok. The answer is on stdout.
- `2` — bad input: unknown stage, missing id, broken JSON, or a file that cannot be read or written. stderr is one JSON object, `{"error":"..."}`. No traceback.

## What this is not

Not a CRM, not a database server, and not an account system. It will not schedule a crew or talk to the inverter. It is the open-job list for one firm: one file to copy, read, and back up, and no service to keep alive. Not a stamped design and not the AFM guide.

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
