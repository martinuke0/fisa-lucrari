import argparse
import json
import os
import sys

from fisa_lucrari.core import STAGES, InputError, add, drop, init, listing, move


def fail(message: str) -> int:
    json.dump({"error": message}, sys.stderr, ensure_ascii=False)
    sys.stderr.write("\n")
    return 2


def main(argv=None) -> int:
    file_default = os.environ.get("JOBS_FILE", "jobs.json")
    file_flags = argparse.ArgumentParser(add_help=False)
    file_flags.add_argument("--file", default=argparse.SUPPRESS)

    parser = argparse.ArgumentParser(prog="fisa-lucrari")
    parser.add_argument("--file", default=file_default, help="Calea către jobs.json (implicit jobs.json sau JOBS_FILE)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("init", parents=[file_flags])

    add_p = sub.add_parser("add", parents=[file_flags])
    add_p.add_argument("--name", required=True)
    add_p.add_argument("--phone", default="")
    add_p.add_argument("--stage", default="Apel")
    add_p.add_argument("--note", default="")

    move_p = sub.add_parser("move", parents=[file_flags])
    move_p.add_argument("--id", type=int, required=True)
    move_p.add_argument("--stage", required=True)

    drop_p = sub.add_parser("drop", parents=[file_flags])
    drop_p.add_argument("--id", type=int, required=True)

    sub.add_parser("list", parents=[file_flags])

    args = parser.parse_args(argv)
    try:
        if args.cmd == "init":
            created = init(args.file)
            print(
                json.dumps(
                    {"file": args.file, "created": created, "stages": list(STAGES)},
                    ensure_ascii=False,
                )
            )
        elif args.cmd == "add":
            job_id = add(args.file, args.name, args.phone, args.stage, args.note)
            print(json.dumps({"id": job_id}, ensure_ascii=False))
        elif args.cmd == "move":
            move(args.file, args.id, args.stage)
            print(json.dumps({"id": args.id, "stage": args.stage}, ensure_ascii=False))
        elif args.cmd == "drop":
            drop(args.file, args.id)
            print(json.dumps({"id": args.id, "dropped": True}, ensure_ascii=False))
        else:
            json.dump(listing(args.file), sys.stdout, ensure_ascii=False, indent=2)
            sys.stdout.write("\n")
    except InputError as exc:
        return fail(str(exc))
    except OSError as exc:
        return fail(f"Nu pot citi sau scrie fișierul: {exc.strerror or exc}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
