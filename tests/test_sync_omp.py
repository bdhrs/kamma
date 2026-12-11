"""Tests for the omp target in scripts/sync.py.

sync_omp() is driven directly against a synthetic root: the function only
writes under the root it is given, so a temp path proves the behaviour without
touching the real ~/.agents directory. The orchestrator copy is compared
verbatim against skills/kamma/SKILL.md, the file omp actually serves.
"""

from __future__ import annotations

import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS))

import sync  # noqa: E402


def command(base: str, body: str = "step body") -> sync.Command:
    return sync.Command(
        base=base,
        description=f"{base} description",
        body=body,
        source=sync.COMMANDS_DIR / f"{base}.md",
    )


def commands() -> list[sync.Command]:
    return [
        command("kamma", "single-run body"),
        command("0-setup"),
        command("1-plan"),
        command("quick"),
    ]


def test_registration_pins_the_omp_target() -> None:
    labels = [target.label for target in sync.get_targets(True)]
    assert labels[-1] == "omp"
    assert sync.SYNCERS["omp"] is sync.sync_omp
    assert sync.COMMAND_PREFIX["omp"] == "kamma skills"


def test_fresh_install_creates_orchestrator_step_skills_and_templates(
    tmp_path: Path,
) -> None:
    foreign = tmp_path / "skills" / "humanizer"
    foreign.mkdir(parents=True)
    (foreign / "SKILL.md").write_text("mine", encoding="utf-8")

    sync.sync_omp(tmp_path, commands())

    orchestrator = tmp_path / "skills" / "kamma" / "SKILL.md"
    assert orchestrator.read_text(encoding="utf-8") == (
        sync.SKILLS_DIR / "kamma" / "SKILL.md"
    ).read_text(encoding="utf-8")
    step = tmp_path / "skills" / "kamma-1-plan" / "SKILL.md"
    text = step.read_text(encoding="utf-8")
    assert text.startswith("---\nname: kamma-1-plan\n")
    assert "1-plan description" in text
    assert "step body" in text
    assert (
        tmp_path / "skills" / "kamma-0-setup" / "templates" / "workflow.md"
    ).is_file()
    assert not (tmp_path / "skills" / "kamma-kamma").exists()
    assert (foreign / "SKILL.md").read_text(encoding="utf-8") == "mine"


def test_rerun_updates_changed_skill_content(tmp_path: Path) -> None:
    sync.sync_omp(tmp_path, commands())
    step = tmp_path / "skills" / "kamma-quick" / "SKILL.md"
    step.write_text("stale", encoding="utf-8")
    orchestrator = tmp_path / "skills" / "kamma" / "SKILL.md"
    orchestrator.write_text("stale orchestrator", encoding="utf-8")

    sync.sync_omp(tmp_path, [command("kamma"), command("quick", "quick body v2")])

    assert "quick body v2" in step.read_text(encoding="utf-8")
    assert orchestrator.read_text(encoding="utf-8") == (
        sync.SKILLS_DIR / "kamma" / "SKILL.md"
    ).read_text(encoding="utf-8")


def test_stale_step_skill_is_swept(tmp_path: Path) -> None:
    stale = tmp_path / "skills" / "kamma-5-status"
    stale.mkdir(parents=True)
    (stale / "SKILL.md").write_text("deleted upstream", encoding="utf-8")

    sync.sync_omp(tmp_path, commands())

    assert not stale.exists()


def test_existing_symlink_is_replaced_by_a_real_copy(tmp_path: Path) -> None:
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "keep.txt").write_text("untouched", encoding="utf-8")
    (tmp_path / "skills").mkdir()
    (tmp_path / "skills" / "kamma").symlink_to(elsewhere)

    sync.sync_omp(tmp_path, commands())

    installed = tmp_path / "skills" / "kamma"
    assert installed.is_dir()
    assert not installed.is_symlink()
    assert (installed / "SKILL.md").is_file()
    assert (elsewhere / "keep.txt").read_text(encoding="utf-8") == "untouched"
