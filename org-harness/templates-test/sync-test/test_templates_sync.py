# -*- coding: utf-8 -*-
"""tests 五层 README 与组织模板库的同步校验（兼容 .egv/manifest.json 与传统 docs/egv-std 布局）。"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import pytest
except ImportError:
    pytest = None


def _discover_paths() -> tuple[Path, Path]:
    cwd = Path.cwd().resolve()
    for cand in (cwd, *cwd.parents):
        mf = cand / ".egv" / "manifest.json"
        if mf.is_file():
            egv_home = json.loads(mf.read_text(encoding="utf-8")).get("egv_home")
            if egv_home:
                return cand, Path(egv_home).resolve() / "org-harness" / "templates-test"
    for start in (cwd, Path(__file__).resolve()):
        for cand in (start, *start.parents):
            if (cand / "CLAUDE.md").is_file():
                return cand, cand / "docs" / "egv-std" / "org-harness" / "templates-test"
    raise RuntimeError("未找到项目根（向上查找 .egv/manifest.json 或 CLAUDE.md 失败）")


_REPO_ROOT, _TEMPLATES_DIR = _discover_paths()
_TEST_LAYERS = ["unit", "integration", "contract", "e2e", "regression"]


def _layer_status(layer: str) -> tuple[str, str]:
    template_path = _TEMPLATES_DIR / layer / "README.md"
    if not template_path.is_file():
        return "missing-template", f"组织模板缺失：{template_path}"
    instance_path = _REPO_ROOT / "tests" / layer / "README.md"
    if not instance_path.exists():
        return "skip", f"tests/{layer}/ 尚未懒落位（folder-convention #structure）"
    template_lines = template_path.read_text(encoding="utf-8").splitlines()
    instance_lines = instance_path.read_text(encoding="utf-8").splitlines()
    if instance_lines[: len(template_lines)] != template_lines:
        return "drift", "就地改写了模板内容（只允许在模板内容之后追加小节）"
    return "pass", "与模板一致"


if pytest is not None:
    @pytest.mark.parametrize("layer", _TEST_LAYERS)
    def test_readme_instance_has_template_prefix(layer: str):
        status, detail = _layer_status(layer)
        if status == "skip":
            pytest.skip(detail)
        assert status == "pass", detail


def main() -> int:
    failed = 0
    for layer in _TEST_LAYERS:
        status, detail = _layer_status(layer)
        print(f"{status:<16} tests/{layer}/README.md：{detail}")
        if status in ("drift", "missing-template"):
            failed = 1
    return failed


if __name__ == "__main__":
    sys.exit(main())
