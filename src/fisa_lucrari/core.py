import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path

STAGES = ("Apel", "Teren", "Ofertă", "Dosar", "Montaj", "Gata")


class InputError(Exception):
    pass


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _check_stage(stage):
    if stage not in STAGES:
        raise InputError("Etapă necunoscută. Alege din: " + ", ".join(STAGES))


def load(path):
    path = Path(path)
    if not path.exists():
        return {"version": 1, "jobs": []}
    try:
        raw = path.read_text(encoding="utf-8")
    except UnicodeError as exc:
        raise InputError("Fișierul nu este text UTF-8") from exc
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise InputError("JSON invalid") from exc
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("jobs"), list):
        raise InputError("Fișierul de lucrări trebuie să aibă version 1 și o listă jobs")
    for job in data["jobs"]:
        if not isinstance(job, dict) or isinstance(job.get("id"), bool) or not isinstance(job.get("id"), int):
            raise InputError("O lucrare din fișier nu are id numeric")
    return data


def save(path, doc):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix="." + path.name + ".", suffix=".tmp", dir=path.parent)
    tmp_path = Path(tmp_name)
    replaced = False
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(doc, handle, ensure_ascii=False, indent=2)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
        replaced = True
    finally:
        if not replaced:
            try:
                tmp_path.unlink()
            except OSError:
                pass


def init(path):
    path = Path(path)
    if path.exists():
        load(path)
        return False
    save(path, {"version": 1, "jobs": []})
    return True


def _next_id(jobs):
    highest = 0
    for job in jobs:
        highest = max(highest, int(job["id"]))
    return highest + 1


def add(path, name, phone, stage, note):
    _check_stage(stage)
    doc = load(path)
    job_id = _next_id(doc["jobs"])
    doc["jobs"].append(
        {
            "id": job_id,
            "name": (name or "").strip(),
            "phone": (phone or "").strip(),
            "stage": stage,
            "note": (note or "").strip(),
            "updated_at": _now(),
        }
    )
    save(path, doc)
    return job_id


def move(path, job_id, stage):
    _check_stage(stage)
    doc = load(path)
    for job in doc["jobs"]:
        if job["id"] == job_id:
            job["stage"] = stage
            job["updated_at"] = _now()
            save(path, doc)
            return
    raise InputError(f"Nu există lucrarea {job_id}")


def drop(path, job_id):
    doc = load(path)
    kept = [job for job in doc["jobs"] if job["id"] != job_id]
    if len(kept) == len(doc["jobs"]):
        raise InputError(f"Nu există lucrarea {job_id}")
    doc["jobs"] = kept
    save(path, doc)


def listing(path):
    return list(load(path)["jobs"])
