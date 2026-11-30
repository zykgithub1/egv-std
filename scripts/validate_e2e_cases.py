"""E2E 用例文件机器校验（用例格式规范见 tests/e2e/README.md 与模板 Excel）。

用法：python validate_e2e_cases.py <用例目录或文件> [...]（默认 tests/e2e/，即 project-harness/folder-convention.md #structure 约定的用例落位）
退出码：0 = 全部通过；1 = 存在 ERROR。
ERROR = 阻断（进不了内部审核）；WARN = 提示人工看一眼。
"""

import re
import sys
from pathlib import Path

ID_PATTERN = re.compile(r"TC-[A-Z]+-\d{3}")
ASSERT_PATTERN = re.compile(r"应(看到|显示|跳转到|看不到|被拦截|停留在)")
ACTION_KEYWORDS = ("打开", "点击", "输入", "选择", "勾选", "上传")
FORBIDDEN_VAGUE = ("大概", "简单做", "差不多", "稳定一点", "TODO", "TBD")


def collect(paths):
    files = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            files.extend(sorted(p.rglob("TC-*.md")))
        elif p.is_file():
            files.append(p)
        else:
            print(f"ERROR 路径不存在: {p}")
            return None
    return files


def check_file(path: Path):
    errors, warns = [], []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"{path}: 文件不是 UTF-8 编码"], []
    lines = text.splitlines()

    heading = next((l for l in lines if l.startswith("# ")), None)
    if not heading:
        errors.append(f"{path}: 缺少一级标题（应为「# TC-模块-序号 用例标题」）")
    else:
        m = ID_PATTERN.search(heading)
        if not m:
            errors.append(f"{path}: 标题缺少用例编号（格式 TC-<模块>-<三位序号>）")
        elif m.group(0) != path.stem:
            errors.append(f"{path}: 文件名 {path.stem} 与标题编号 {m.group(0)} 不一致")

    body = "\n".join(lines)
    for field, label in (("模块", "模块行"), ("优先级", "优先级"), ("类型", "类型行")):
        if f"{field}：" not in body and f"{field}:" not in body:
            errors.append(f"{path}: 缺少「{label}」（元信息行：模块/优先级/类型）")
    if "前置" not in body:
        errors.append(f"{path}: 缺少前置条件行")

    step_lines = [l for l in lines if re.match(r"^\d+\.\s", l)]
    if not step_lines:
        errors.append(f"{path}: 没有任何编号步骤")
    else:
        numbers = [int(re.match(r"^(\d+)\.", l).group(1)) for l in step_lines]
        if numbers != list(range(1, len(numbers) + 1)):
            errors.append(f"{path}: 步骤编号不连续（应为 1..{len(numbers)}，实际 {numbers}）")

    if not any(ASSERT_PATTERN.search(l) for l in step_lines):
        errors.append(f"{path}: 缺少断言句（步骤须至少一条以「应看到/应显示/…」开头）")

    for l in step_lines:
        content = re.sub(r"^\d+\.\s*", "", l)
        has_element_quote = '"' in content or "“" in content
        if (any(k in content for k in ACTION_KEYWORDS)
                and not content.startswith("打开")
                and not has_element_quote):
            warns.append(f"{path}: 动作步骤建议用引号标出元素文字 -> {content[:40]}")

    for word in FORBIDDEN_VAGUE:
        if word in body:
            warns.append(f"{path}: 出现模糊表述「{word}」，请具体化")

    return errors, warns


def main():
    paths = sys.argv[1:] or ["tests/e2e"]
    files = collect(paths)
    if files is None:
        return 1
    if not files:
        print(f"ERROR 未找到任何 TC-*.md 用例文件: {', '.join(paths)}")
        return 1

    total_err = 0
    for f in files:
        errors, warns = check_file(f)
        total_err += len(errors)
        for e in errors:
            print(f"ERROR {e}")
        for w in warns:
            print(f"WARN  {w}")
        if not errors and not warns:
            print(f"OK    {f}")

    print(f"\n共检查 {len(files)} 个用例文件，ERROR {total_err} 个，WARN 见上。")
    return 1 if total_err else 0


if __name__ == "__main__":
    sys.exit(main())
