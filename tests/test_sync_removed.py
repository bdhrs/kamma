"""Sync deletes what it once wrote for removed tools, and nothing else."""

from __future__ import annotations

from pathlib import Path

import pytest

from test_sync_targets import run_sync

PI_OURS = [
    ".pi/agent/skills/kamma/SKILL.md",
    ".pi/agent/skills/kamma-1-plan/SKILL.md",
    ".pi/agent/skills/kamma-0-setup/SKILL.md",
    ".pi/agent/skills/kamma-0-setup/templates/workflow.md",
    ".pi/agent/prompts/kamma.md",
    ".pi/agent/prompts/kamma-1-plan.md",
]
QWEN_OURS = [
    ".qwen/extensions/kamma/qwen-extension.json",
    ".qwen/extensions/kamma/QWEN.md",
    ".qwen/extensions/kamma/commands/kamma/kamma.toml",
    ".qwen/extensions/kamma/commands/kamma/5-status.toml",
    ".qwen/extensions/kamma/templates/workflow.md",
]
USERS = [
    ".pi/agent/skills/kamma-2-do/notes.txt",
    ".pi/agent/skills/humanizer/SKILL.md",
    ".pi/agent/prompts/other.md",
    # Sync never wrote these names for the tool they sit under.
    ".pi/agent/prompts/kamma-kamma.md",
    ".pi/agent/prompts/kamma-status.md",
    ".pi/agent/prompts/kamma-1-plan-egm.md",
    ".pi/agent/prompts/kamma-eval.md",
    ".pi/agent/prompts/kamma-one-shot.md",
    ".pi/agent/prompts/kamma-5-status.md",
    ".pi/agent/skills/kamma-kamma/SKILL.md",
    ".pi/agent/skills/kamma-status/SKILL.md",
    ".pi/agent/skills/kamma-one-shot/SKILL.md",
    ".pi/agent/skills/kamma-5-status/SKILL.md",
    ".qwen/extensions/kamma/commands/kamma/status.toml",
    ".qwen/extensions/kamma/commands/kamma/one-shot.toml",
    ".qwen/extensions/kamma/commands/kamma/notes.txt",
    ".qwen/QWEN.md",
]


def make(home: Path, names: list[str]) -> None:
    for name in names:
        path = home / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x\n", encoding="utf-8")


def test_removed_tools_are_cleaned_up(tmp_path: Path) -> None:
    make(tmp_path, PI_OURS + QWEN_OURS + USERS)
    elsewhere = tmp_path / "elsewhere"
    make(elsewhere, ["SKILL.md"])
    link = tmp_path / ".pi/agent/skills/kamma-quick"
    link.symlink_to(elsewhere)

    result = run_sync(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert [n for n in PI_OURS + QWEN_OURS if (tmp_path / n).exists()] == []
    assert [n for n in USERS if not (tmp_path / n).is_file()] == []
    assert link.is_symlink() and (elsewhere / "SKILL.md").is_file()
    assert not (tmp_path / ".pi/agent/skills/kamma-0-setup").exists()
    assert "notes.txt" in result.stdout.replace("\n", "")


def test_a_linked_folder_of_a_removed_tool_is_not_entered(tmp_path: Path) -> None:
    elsewhere = tmp_path / "elsewhere"
    make(elsewhere, ["qwen-extension.json"])
    link = tmp_path / ".qwen/extensions/kamma"
    link.parent.mkdir(parents=True)
    link.symlink_to(elsewhere)

    run_sync(tmp_path)

    assert (elsewhere / "qwen-extension.json").is_file()


@pytest.mark.parametrize("linked", [".pi", ".qwen", ".qwen/extensions"])
def test_a_linked_parent_folder_is_not_entered(tmp_path: Path, linked: str) -> None:
    make(tmp_path, PI_OURS + QWEN_OURS)
    real = tmp_path / "dotfiles"
    (tmp_path / linked).rename(real)
    (tmp_path / linked).symlink_to(real)
    before = sorted(str(p) for p in real.rglob("*"))

    result = run_sync(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert sorted(str(p) for p in real.rglob("*")) == before


def test_hand_made_kamma_names_are_kept(tmp_path: Path) -> None:
    mine = [
        ".pi/agent/skills/kamma-mine/SKILL.md",
        ".pi/agent/prompts/kamma-mine.md",
        ".qwen/extensions/kamma/commands/kamma/mine.toml",
    ]
    make(tmp_path, mine)
    (tmp_path / ".pi/agent/skills/kamma-empty").mkdir()

    result = run_sync(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert [n for n in mine if not (tmp_path / n).is_file()] == []
    assert (tmp_path / ".pi/agent/skills/kamma-empty").is_dir()


def test_one_bad_file_does_not_stop_the_cleanup(tmp_path: Path) -> None:
    make(tmp_path, PI_OURS + QWEN_OURS + [".qwen/extensions/kamma/x[/y]"])
    locked = tmp_path / ".pi/agent/skills/kamma-1-plan"
    locked.chmod(0o500)
    try:
        result = run_sync(tmp_path)
    finally:
        locked.chmod(0o700)

    assert result.returncode == 0, result.stdout + result.stderr
    assert [n for n in QWEN_OURS if (tmp_path / n).exists()] == []


def test_empty_folders_sync_never_wrote_are_kept(tmp_path: Path) -> None:
    make(tmp_path, PI_OURS + QWEN_OURS)
    mine = [
        ".qwen/extensions/kamma/my-empty",
        ".pi/agent/skills/kamma-2-do/my-empty",
    ]
    for name in mine:
        (tmp_path / name).mkdir(parents=True)
    make(tmp_path, [".pi/agent/skills/kamma-2-do/SKILL.md"])

    result = run_sync(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
    assert [n for n in mine if not (tmp_path / n).is_dir()] == []


def test_an_unprintable_file_name_does_not_stop_sync(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("PYTHONIOENCODING", "cp1252")
    make(tmp_path, QWEN_OURS + [".qwen/extensions/kamma/ā.txt"])

    result = run_sync(tmp_path)

    assert result.returncode == 0, result.stdout + result.stderr
