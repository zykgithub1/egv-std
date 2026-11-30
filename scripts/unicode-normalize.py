#!/usr/bin/env python3
"""unicode-normalize: 扫描并归一化文本中的非常规 Unicode 字符。

用法:
    python scripts/unicode-normalize.py scan  < input.txt   # 报告问题字符
    python scripts/unicode-normalize.py apply < input.txt   # 输出归一化后的文本
"""
from __future__ import annotations

import io
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

# 统一字符定义：scan 与 apply 共用同一份清单，避免两侧漂移

# 空白符变体 → 半角空格（含全角空格 U+3000）
_WS_TO_SPACE: dict[str, str] = {
    " ": " ",
    " ": " ", " ": " ", " ": " ", " ": " ",
    " ": " ", " ": " ", " ": " ", " ": " ",
    " ": " ", " ": " ", " ": " ", "　": " ",
}

# 零宽字符、隐形格式控制符与软连字符 → 删除
_DELETE_CHARS: tuple[str, ...] = (
    "​", "‌", "‍", "­", "﻿",
    # 词连接符（Notion 等用作隐形连接）
    "⁠",
    # 双向文本控制符（从网页/Word 复制时混入）
    "‎", "‏", "‪", "‫", "‬", "‭", "‮",
    "⁦", "⁧", "⁨", "⁩",
) + tuple(map(chr, range(0xFE00, 0xFE10)))  # 变体选择符 VS1-VS16

# 印刷体标点 → ASCII
_PUNCT_TO_ASCII: dict[str, str] = {
    "“": '"', "”": '"',
    "‘": "'", "’": "'",
    "–": "-", "—": "-",
    "…": "...",
}

# 单趟完成全部替换（str.maketrans 的 None 值表示删除）
_TRANSLATION_TABLE: dict[int, str | None] = str.maketrans(
    {**_WS_TO_SPACE, **{ch: None for ch in _DELETE_CHARS}, **_PUNCT_TO_ASCII}
)

_PROBLEM_CODEPOINTS: set[int] = set(_TRANSLATION_TABLE)


@dataclass(frozen=True)
class Issue:
    index: int
    char: str
    codepoint: str
    name: str


def scan_text(text: str) -> list[Issue]:
    issues: list[Issue] = []
    for idx, ch in enumerate(text):
        cp = ord(ch)
        if cp in _PROBLEM_CODEPOINTS:
            issues.append(Issue(idx, ch, f"U+{cp:04X}", unicodedata.name(ch, "UNKNOWN")))
    return issues


def normalize_text(text: str) -> str:
    return unicodedata.normalize("NFC", text).translate(_TRANSLATION_TABLE)


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(f"用法: python {Path(argv[0]).name} <scan|apply> < 输入文件", file=sys.stderr)
        return 2
    mode = argv[1]
    # 显式 UTF-8 且关闭换行转换，保证管道 IO 字节级精确
    stdin = io.TextIOWrapper(sys.stdin.buffer, encoding="utf-8", newline="")
    stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", newline="")
    content = stdin.read()
    if mode == "scan":
        for issue in scan_text(content):
            stdout.write(f"{issue.index}\t{issue.codepoint}\t{issue.name}\t{issue.char!r}\n")
    elif mode == "apply":
        stdout.write(normalize_text(content))
    else:
        print(f"未知模式: {mode}（支持 scan | apply）", file=sys.stderr)
        return 2
    stdout.flush()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
