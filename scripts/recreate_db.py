import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from app.extensions import db  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Apaga e recria o banco de desenvolvimento.")
    parser.add_argument("--yes", action="store_true", help="não pedir confirmação")
    args = parser.parse_args()
    if not args.yes:
        answer = input("Isso apagará todos os usuários e acessos. Digite RECRIAR: ")
        if answer != "RECRIAR":
            print("Operação cancelada.")
            return 1
    app = create_app()
    with app.app_context():
        db.drop_all()
        db.create_all()
    print("Banco recriado com sucesso.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

