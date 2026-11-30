#!/usr/bin/env python3
"""UserPromptSubmit hook：症状式/模糊输入的确定性触发提醒（动态路径 + UTF-8）。"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

TRIGGERS = re.compile(
    r"不起作用|没生效|报错了|帮我看看|为什么.*(失败|不行|不对)|"
    r"我已经装了|以前是正常的|配置没问题|没看到.*(效果|变化)"
)


def _skill_path(cwd: Path) -> str:
    for cand in (cwd, *cwd.parents):
        mf = cand / ".egv" / "manifest.json"
        if mf.is_file():
            try:
                egv_home = json.loads(mf.read_text(encoding="utf-8")).get("egv_home")
                if egv_home:
                    return f"{Path(egv_home).resolve().as_posix()}/skills/intent-restore-forensic/SKILL.md"
            except (OSError, json.JSONDecodeError, TypeError):
                pass
            break
    return "docs/egv-std/skills/intent-restore-forensic/SKILL.md"


def main() -> None:
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig") or "{}")
        prompt = payload.get("prompt") or payload.get("user_prompt") or payload.get("text") or ""
        if isinstance(prompt, str) and TRIGGERS.search(prompt):
            cwd = Path(payload.get("cwd") or Path.cwd()).resolve()
            skill_ref = _skill_path(cwd)
            reminder = (
                "【egv-std 意图澄清触发】本条输入为症状式/模糊输入。"
                f"按 AGENTS.md 第 10 条意图，立即阅读并遵循 {skill_ref} 后再回应。"
            )
            raw = json.dumps(
                {"additionalContext": reminder, "additional_context": reminder},
                ensure_ascii=False,
            ).encode("utf-8")
            buf = getattr(sys.stdout, "buffer", None)
            if buf is not None:
                buf.write(raw)
            else:
                sys.stdout.write(raw.decode("utf-8", errors="replace"))
    except Exception:
        return


if __name__ == "__main__":
    main()
