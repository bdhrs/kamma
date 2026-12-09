"""Lint Kamma command prompts: broken section refs, unknown slash commands, duplicated gate text."""

import re
import sys
from pathlib import Path

repo = Path(sys.argv[1])
cmds = sorted((repo / "commands").glob("*.md"))
known = {p.stem for p in cmds} | {"kamma"}
slash_known = set()
for s in known:
    slash_known.add(s)

problems = []
for p in cmds:
    text = p.read_text(encoding="utf-8")
    headings = set(re.findall(r"^#{1,4}\s+(\d+\.\d+)\b", text, re.M))
    # references like "Section 4.0", "§5.2", "sections 3.0 through 6.0"
    for m in re.finditer(
        r"(?:Section|Sections|section|sections|§)\s*(\d+\.\d+)(?:\s*(?:through|–|-|and|to)\s*(\d+\.\d+))?",
        text,
    ):
        for ref in filter(None, m.groups()):
            if ref not in headings:
                problems.append(
                    (p.name, f"section ref {ref!r} has no heading in this file")
                )
    for m in re.finditer(r"`/kamma(?::([a-z0-9-]+))?", text):
        name = m.group(1)
        if name and name not in known:
            problems.append(
                (p.name, f"slash command /kamma:{name} has no file in commands/")
            )
    # heading numbers in order
    nums = re.findall(r"^##\s+(\d+\.\d+)\b", text, re.M)
    fl = [float(n) for n in nums]
    if fl != sorted(fl):
        problems.append((p.name, f"top-level section numbers not ascending: {nums}"))
    if len(nums) != len(set(nums)):
        problems.append((p.name, f"duplicate section number in {nums}"))
print(f"commands scanned: {len(cmds)}")
for f, msg in problems:
    print(f"  {f}: {msg}")
print(f"problems: {len(problems)}")
missing_total = 0

# README table and AGENTS/CLAUDE layout list should name every command
for doc in ("README.md", "AGENTS.md", "skills/kamma/SKILL.md"):
    t = (repo / doc).read_text(encoding="utf-8")
    missing = [
        s
        for s in sorted(known)
        if s != "kamma"
        and not re.search(rf"/kamma:{re.escape(s)}(?![\w-])|`{re.escape(s)}`", t)
    ]
    print(f"{doc}: commands not mentioned by name -> {missing}")
    missing_total += len(missing)

# verbatim paragraph duplication across commands and SKILL.md
files = cmds + [repo / "skills/kamma/SKILL.md"]
paras = {}
for f in files:
    for para in re.split(r"\n\s*\n", f.read_text(encoding="utf-8")):
        para = " ".join(para.split())
        if len(para) >= 200:
            paras.setdefault(para, set()).add(
                f.name if f.parent.name == "commands" else "SKILL.md"
            )
dups = {k: v for k, v in paras.items() if len(v) > 1}
print(f"paragraphs >=200 chars appearing verbatim in 2+ files: {len(dups)}")
print(f"  chars in those paragraphs (counted once): {sum(len(k) for k in dups)}")
total = sum(len(f.read_text(encoding="utf-8")) for f in files)
print(f"  total prompt chars in {len(files)} files: {total}")
sys.exit(1 if problems or missing_total else 0)
