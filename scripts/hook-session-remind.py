#!/usr/bin/env python3
"""SessionStart hook：每会话纪律卡的确定性上下文注入（动态路径 + UTF-8）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def _build_card(cwd: Path) -> str:
    for cand in (cwd, *cwd.parents):
        mf = cand / ".egv" / "manifest.json"
        if mf.is_file():
            try:
                egv_home = json.loads(mf.read_text(encoding="utf-8")).get("egv_home")
                if egv_home:
                    hp = Path(egv_home).resolve().as_posix()
                    return (
                        "【egv-std 每会话纪律卡】\n"
                        "1. 动手前先查动作→必读映射表（.egv/project-baseline.md #action-triggers）："
                        "命中行必读对应细则，预期锚点缺失则停止报告；读完用一两句话复述将遵守的约束。\n"
                        f"2. TDD 先行：业务代码变更先写失败测试再实现（{hp}/org-harness/tdd-spec.md）。\n"
                        "3. 收尾必跑交付闸口（egv gate），并将证据落位 artifacts/evidences/ 后才可宣布完成。\n"
                        "4. 症状式/模糊输入（\"不起作用\"\"没生效\"\"帮我看看为什么\"\"我已经装了X\"类）："
                        f"先读 {hp}/skills/intent-restore-forensic/SKILL.md 再回应，禁止按字面直接推理。\n"
                        "5. 目录守卫已由 PreToolUse hook 机器强制；创建新目录前自查 .egv/guard-config.json。"
                    )
            except (OSError, json.JSONDecodeError, TypeError):
                pass
            break
    return (
        "【egv-std 每会话纪律卡】\n"
        "1. 动手前先查动作→必读映射表（docs/egv-std/project-harness/project-baseline.md #action-triggers）："
        "命中行必读对应细则，预期锚点缺失则停止报告；读完用一两句话复述将遵守的约束。\n"
        "2. TDD 先行：业务代码变更先写失败测试再实现（docs/egv-std/org-harness/tdd-spec.md）。\n"
        "3. 收尾必跑交付闸口（bash docs/egv-std/scripts/verify-delivery-gate.sh），并将证据落位 artifacts/evidences/ 后才可宣布完成。\n"
        "4. 症状式/模糊输入（\"不起作用\"\"没生效\"\"帮我看看为什么\"\"我已经装了X\"类）："
        "先读 docs/egv-std/skills/intent-restore-forensic/SKILL.md 再回应，禁止按字面直接推理。\n"
        "5. 目录守卫已由 PreToolUse hook 机器强制；创建新目录前自查 docs/egv-std/project-harness/guard-config.json。"
    )


def main() -> None:
    try:
        raw_in = sys.stdin.buffer.read().decode("utf-8-sig")
        payload = json.loads(raw_in) if raw_in.strip() else {}
        cwd = Path(payload.get("cwd") or Path.cwd()).resolve()
        card = _build_card(cwd)
        raw = json.dumps(
            {"additionalContext": card, "additional_context": card},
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
