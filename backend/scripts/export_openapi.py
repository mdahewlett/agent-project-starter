import argparse
import json
from pathlib import Path

from app.main import create_app

DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "openapi.json"


def main() -> int:
    parser = argparse.ArgumentParser(description="Export or verify the frontend's offline OpenAPI contract.")
    parser.add_argument("--check", action="store_true", help="Fail if the existing contract differs; never rewrite it.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    output: Path = args.output
    schema = json.dumps(create_app().openapi(), indent=2, sort_keys=True) + "\n"

    if args.check:
        if not output.exists() or output.read_text(encoding="utf-8") != schema:
            print(f"OpenAPI contract is stale: {output}. Run make sdk to regenerate it and the frontend client.")
            return 1
        print(f"OpenAPI contract is current: {output}")
        return 0

    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(schema, encoding="utf-8")
    print(f"Exported OpenAPI contract: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
