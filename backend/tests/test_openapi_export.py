import subprocess
import sys
from pathlib import Path


def test_export_check_rejects_stale_contract_without_rewriting_it(tmp_path: Path) -> None:
    stale_contract = tmp_path / "openapi.json"
    stale_contract.write_text("{}\n", encoding="utf-8")
    backend = Path(__file__).resolve().parents[1]

    result = subprocess.run(
        [sys.executable, "scripts/export_openapi.py", "--check", "--output", str(stale_contract)],
        cwd=backend,
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "OpenAPI contract is stale" in result.stdout
    assert stale_contract.read_text(encoding="utf-8") == "{}\n"
