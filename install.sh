#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${EGV_GIT_URL:-https://github.com/zykgithub1/egv-std.git}"
BRANCH="${EGV_GIT_BRANCH:-main}"
EGV_HOME="${EGV_HOME:-$HOME/.egv-std}"

echo "==> 安装 egv-std 到 $EGV_HOME"

if ! command -v git >/dev/null 2>&1; then
  echo "Error: 未找到 git，请先安装 git。" >&2
  exit 1
fi

HAS_PY=0
if command -v uv >/dev/null 2>&1 && uv run --no-project python -c "import sys; assert sys.version_info >= (3, 10)" >/dev/null 2>&1; then
  HAS_PY=1
elif command -v python3 >/dev/null 2>&1 && python3 -c "import sys; assert sys.version_info >= (3, 10)" >/dev/null 2>&1; then
  HAS_PY=1
elif command -v python >/dev/null 2>&1 && python -c "import sys; assert sys.version_info >= (3, 10)" >/dev/null 2>&1; then
  HAS_PY=1
fi
if [ "$HAS_PY" -ne 1 ]; then
  echo "Error: 未找到可用的 uv 或 Python 3.10+ 运行时。" >&2
  exit 1
fi

if [ -d "$EGV_HOME/.git" ]; then
  echo "==> 检测到已有安装，拉取最新版本..."
  git -C "$EGV_HOME" pull --ff-only origin "$BRANCH"
elif [ -e "$EGV_HOME" ] && [ -n "$(ls -A "$EGV_HOME" 2>/dev/null)" ]; then
  echo "Error: 目标目录 $EGV_HOME 已存在且非空（非 Git 仓库），已中止。" >&2
  exit 1
else
  git clone --branch "$BRANCH" "$REPO_URL" "$EGV_HOME"
fi

chmod +x "$EGV_HOME/egv"

PATH_LINE="export PATH=\"$EGV_HOME:\$PATH\""
for rc in "$HOME/.zshrc" "$HOME/.bashrc"; do
  if [ -f "$rc" ] && ! grep -Fq "$EGV_HOME" "$rc"; then
    printf '\n# egv-std CLI\n%s\n' "$PATH_LINE" >> "$rc"
    echo "==> 已写入 PATH 到 $rc"
  fi
done

"$EGV_HOME/egv" --version
echo ""
echo "安装完成！重新打开终端（或执行 source ~/.zshrc / ~/.bashrc）后，进入任意项目根目录执行：egv init"
