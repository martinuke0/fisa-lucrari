import json
import sqlite3
from pathlib import Path

STAGES = ("Apel", "Teren", "Ofertă", "Dosar", "Montaj", "Gata")


def connect(db):
    path = Path(db)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """create table if not exists jobs (
            id integer primary key,
            name text not null,
            phone text not null default '',
            stage text not null,
            note text not null default '',
            updated_at text not null default (datetime('now'))
        )"""
    )
    return conn


def add(db, name, phone, stage, note):
    if stage not in STAGES:
        raise SystemExit(f"Etapă necunoscută. Alege din: {', '.join(STAGES)}")
    with connect(db) as conn:
        cur = conn.execute(
            "insert into jobs (name, phone, stage, note) values (?, ?, ?, ?)",
            (name.strip(), phone.strip(), stage, note.strip()),
        )
        return cur.lastrowid


def move(db, job_id, stage):
    if stage not in STAGES:
        raise SystemExit(f"Etapă necunoscută. Alege din: {', '.join(STAGES)}")
    with connect(db) as conn:
        cur = conn.execute(
            "update jobs set stage = ?, updated_at = datetime('now') where id = ?",
            (stage, job_id),
        )
        if cur.rowcount != 1:
            raise SystemExit(f"Nu există lucrarea {job_id}")


def drop(db, job_id):
    with connect(db) as conn:
        conn.execute("delete from jobs where id = ?", (job_id,))


def listing(db):
    with connect(db) as conn:
        rows = conn.execute("select id, name, phone, stage, note, updated_at from jobs order by id desc").fetchall()
    return [dict(row) for row in rows]
