import json
import subprocess
import sys
from pathlib import Path
from textwrap import dedent


def test_architecture_rules_reject_layer_bypasses_and_allow_intended_boundaries(tmp_path: Path) -> None:
    sources = {
        "src/app/services/invalid.py": """
            import app.adapters.http as client
            from app.adapters.nested.http import Client
            from app import adapters
            import httpx as http
            from openai import OpenAI
            from google.cloud import storage
            from fastapi import HTTPException
            import sqlalchemy as sa
            from sqlmodel import select
            from app.db.session import get_session

            def load_sync():
                import json

            async def load_async():
                from pathlib import Path
        """,
        "src/app/services/valid.py": """
            from app.core.ports import CustomerDirectory
            from app.models.customer import Customer
            from app.repositories.customer import CustomerRepository
            from app.adapters_support import AdapterName
        """,
        "src/app/services/relative.py": """
            from ..adapters.http import HttpDirectory
            from .. import adapters
            import httpx2
        """,
        "src/app/adapters/http.py": """
            import httpx
            from app.core.ports import CustomerDirectory
        """,
        "src/app/core/container.py": """
            def get_directory():
                from app.adapters.http import HttpDirectory
                return HttpDirectory()
        """,
        "src/app/api/customer.py": """
            from fastapi import APIRouter
        """,
        "src/app/repositories/customer.py": """
            from sqlmodel import Session, select
        """,
    }
    for relative_path, source in sources.items():
        path = tmp_path / relative_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(dedent(source).lstrip(), encoding="utf-8")

    backend = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [
            str(Path(sys.executable).with_name("semgrep")),
            "scan",
            "--config",
            str(backend / ".semgrep.yml"),
            "--json",
            "--quiet",
            "--metrics",
            "off",
            "--disable-version-check",
            "src",
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 0, result.stderr + result.stdout
    report = json.loads(result.stdout)
    assert report["errors"] == []
    findings = {
        (finding["check_id"].rsplit(".", 1)[-1], finding["path"], finding["start"]["line"])
        for finding in report["results"]
    }
    invalid_path = "src/app/services/invalid.py"
    assert findings == {
        ("services-no-adapters", invalid_path, 1),
        ("services-no-adapters", invalid_path, 2),
        ("services-no-adapters", invalid_path, 3),
        ("services-no-vendor-sdks", invalid_path, 4),
        ("services-no-vendor-sdks", invalid_path, 5),
        ("services-no-vendor-sdks", invalid_path, 6),
        ("services-no-transport-or-orm", invalid_path, 7),
        ("services-no-transport-or-orm", invalid_path, 8),
        ("services-no-transport-or-orm", invalid_path, 9),
        ("services-no-transport-or-orm", invalid_path, 10),
        ("no-inline-imports-outside-container", invalid_path, 13),
        ("no-inline-imports-outside-container", invalid_path, 16),
        ("services-no-adapters", "src/app/services/relative.py", 1),
        ("services-no-adapters", "src/app/services/relative.py", 2),
        ("services-no-vendor-sdks", "src/app/services/relative.py", 3),
    }
