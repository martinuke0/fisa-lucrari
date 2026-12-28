import argparse
import json
import sys

from fisa_lucrari.core import STAGES, add, drop, listing, move


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="fisa-lucrari")
    parser.add_argument("--db", default="lucrari.sqlite")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("init")
    add_p = sub.add_parser("add")
    add_p.add_argument("--name", required=True)
    add_p.add_argument("--phone", default="")
    add_p.add_argument("--stage", default="Apel")
    add_p.add_argument("--note", default="")
    move_p = sub.add_parser("move")
    move_p.add_argument("--id", type=int, required=True)
    move_p.add_argument("--stage", required=True)
    drop_p = sub.add_parser("drop")
    drop_p.add_argument("--id", type=int, required=True)
    sub.add_parser("list")
    args = parser.parse_args(argv)
    if args.cmd == "init":
        listing(args.db)
        print(json.dumps({"db": args.db, "stages": list(STAGES)}, ensure_ascii=False))
    elif args.cmd == "add":
        job_id = add(args.db, args.name, args.phone, args.stage, args.note)
        print(json.dumps({"id": job_id}, ensure_ascii=False))
    elif args.cmd == "move":
        move(args.db, args.id, args.stage)
        print(json.dumps({"id": args.id, "stage": args.stage}, ensure_ascii=False))
    elif args.cmd == "drop":
        drop(args.db, args.id)
        print(json.dumps({"id": args.id, "dropped": True}, ensure_ascii=False))
    else:
        json.dump(listing(args.db), sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
