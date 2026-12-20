#!/usr/bin/env python3
"""校验 CI 的 markdown 检查真的会失败（而不是把失败吞成 echo）。

只依赖标准库，便于直接在 ubuntu-latest 的 CI 中运行。
用法：python3 tests/verify_ci_validation.py [ci.yml]
"""
import pathlib
import re
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
CI = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".github/workflows/ci.yml"
lines = CI.read_text(encoding="utf-8").splitlines()
start = next(i for i, l in enumerate(lines) if re.search(r"name:\s*Validate markdown", l))
r = next(i for i in range(start, len(lines)) if lines[i].strip() == "run: |")
indent = len(lines[r]) - len(lines[r].lstrip())
block = []
for l in lines[r + 1:]:
    if l.strip() and (len(l) - len(l.lstrip())) <= indent:
        break
    block.append(l[indent + 2:] if l.startswith(" " * (indent + 2)) else l.strip())
run = "\n".join(block)
print("Validate markdown script:", run.strip())


def execute(with_readme: bool) -> int:
    with tempfile.TemporaryDirectory() as tmp:
        if with_readme:
            (pathlib.Path(tmp) / "README.md").write_text("# profile\n", encoding="utf-8")
        return subprocess.run(["bash", "-c", run], cwd=tmp,
                              capture_output=True, text=True).returncode


ok = execute(True)
missing = execute(False)
print("with README:", ok, "without README:", missing)
assert ok == 0, "有 README.md 时校验必须通过"
assert missing != 0, "缺少 README.md 时 CI 必须失败（不能用 || echo 吞掉）"
print("PASS: CI markdown 校验有效")
