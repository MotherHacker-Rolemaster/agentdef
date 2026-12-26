"""Golden cases for the claude importer: title, preamble and source path."""

from pathlib import Path

import pytest
import yaml

from agentdef.adapters._common import AgentDef
from agentdef.adapters.claude.generate import generate
from agentdef.importers.claude.importer import import_claude_md

GOLDEN = Path(__file__).parent / "golden" / "claude-title-preamble"
PREAMBLE = "This repository holds the KGCS specification and its supporting tooling."


@pytest.fixture
def imported(tmp_path):
    return import_claude_md(str(GOLDEN / "CLAUDE.md"), str(tmp_path / "agent"))


def _read(path):
    return path.read_text(encoding="utf-8")


def test_preamble_used_as_role_is_not_repeated(imported):
    assert _read(imported / "instructions" / "core.md") == _read(GOLDEN / "core.md")
    assert generate(AgentDef(str(imported))).count(PREAMBLE) == 1


def test_boilerplate_title_suffix_is_not_part_of_the_name(imported):
    manifest = yaml.safe_load(_read(imported / "manifest.yaml"))
    assert manifest["name"] == "kgcs-spec"
    assert _read(imported / "agent.md") == _read(GOLDEN / "agent.md")


def test_source_is_recorded_as_file_name_only(imported):
    manifest = yaml.safe_load(_read(imported / "manifest.yaml"))
    assert manifest["x-imported-from"]["source_file"] == "CLAUDE.md"
    assert "Source: `CLAUDE.md`\n" in _read(imported / "IMPORT_REPORT.md")


def test_heading_survives_a_round_trip(imported, tmp_path):
    first = tmp_path / "CLAUDE.md"
    first.write_text(generate(AgentDef(str(imported))), encoding="utf-8")
    again = import_claude_md(str(first), str(tmp_path / "again"))
    assert _read(again / "agent.md") == _read(imported / "agent.md")
