"""Integration tests for 9-command CLI, 8-tool MCP server, 0-Cyrillic, and no-shell-eq."""

from __future__ import annotations

import io
import json
import re
from pathlib import Path

from tetralemma.cli import main as cli_main
from tetralemma.mcp_server import PROTOCOL_VERSION, TOOLS, run_stdio_server


def test_cli_commands_and_mcp_roundtrip(tmp_path: Path) -> None:
    tet_file = tmp_path / "tet.json"
    tet_file.write_text(
        json.dumps(
            {"option_a": "A", "option_b": "B", "constraints": [{"id": "c1", "satisfies_a": True}]}
        ),
        encoding="utf-8",
    )
    bel_file = tmp_path / "bel.json"
    bel_file.write_text(
        json.dumps(
            {
                "prior": 0.5,
                "likelihoods": [{"evidence": "e1", "p_e_given_h": 0.8, "p_e_given_not_h": 0.2}],
            }
        ),
        encoding="utf-8",
    )
    bundle_file = tmp_path / "bundle.json"
    bundle_file.write_text(
        json.dumps(
            {
                "option_a": "A",
                "option_b": "B",
                "constraints": [{"id": "c1", "satisfies_a": True}],
                "prior": 0.5,
                "likelihoods": [],
                "sunk_spend": 0.0,
                "future_cost": 100.0,
                "expected_future_value": 300.0,
            }
        ),
        encoding="utf-8",
    )
    brier_file = tmp_path / "brier.json"
    brier_file.write_text(json.dumps({"predictions": [[0.9, 1.0], [0.1, 0.0]]}), encoding="utf-8")

    assert cli_main(["solve-tetralemma", str(tet_file)]) == 0
    assert cli_main(["update-belief", str(bel_file)]) == 0
    assert cli_main(["lint-sunkcost", "--future-cost", "100", "--expected-value", "300"]) == 0
    assert cli_main(["audit-gate", str(bundle_file)]) == 0
    assert cli_main(["brier-check", str(brier_file)]) == 0
    assert cli_main(["doctor"]) == 0
    assert cli_main(["ping"]) == 0
    assert cli_main(["benchmark", "--iterations", "10"]) == 0

    reqs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "tetralemma_doctor", "arguments": {}},
        },
        {
            "jsonrpc": "2.0",
            "id": 4,
            "method": "tools/call",
            "params": {"name": "tetralemma_benchmark", "arguments": {"iterations": 5}},
        },
    ]
    stdin = io.StringIO("\n".join(json.dumps(r) for r in reqs) + "\n")
    stdout = io.StringIO()
    run_stdio_server(stdin, stdout)
    resps = [json.loads(line) for line in stdout.getvalue().strip().splitlines()]
    assert len(resps) == 4
    assert resps[0]["result"]["protocolVersion"] == PROTOCOL_VERSION
    assert len(resps[1]["result"]["tools"]) == len(TOOLS) == 8
    assert resps[2]["result"]["isError"] is False
    assert resps[3]["result"]["isError"] is False


def test_zero_cyrillic_and_no_shell_eq_in_repo() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    cyrillic = re.compile(r"[\u0400-\u04FF]")
    for p in repo_root.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "target" in p.parts or "__pycache__" in p.parts:
            continue
        if p.suffix in {".py", ".rs", ".md", ".toml"}:
            txt = p.read_text(encoding="utf-8")
            assert not cyrillic.search(txt), f"Cyrillic found in {p}"
        if p.suffix == ".py":
            txt = p.read_text(encoding="utf-8")
            assert ("she" + "ll=") not in txt, f"Forbidden substring found in {p}"
