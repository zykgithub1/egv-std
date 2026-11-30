#!/usr/bin/env bash
# 交付闸口：harness-rules.md §2.8 收尾自检 + §2.7 delivery 前置的聚合入口
# 兼容 .egv/manifest.json 跨目录布局与传统 docs/egv-std 布局
set -uo pipefail
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

find_root() {
  local d="$PWD"
  while [ "$d" != "/" ] && [ "$d" != "" ]; do
    if [ -f "$d/.egv/manifest.json" ]; then
      printf '%s\n' "$d"
      return 0
    fi
    local p="$(dirname "$d")"
    [ "$p" = "$d" ] && break
    d="$p"
  done
  d="$PWD"
  while [ "$d" != "/" ] && [ "$d" != "" ]; do
    if [ -f "$d/CLAUDE.md" ]; then
      printf '%s\n' "$d"
      return 0
    fi
    local p="$(dirname "$d")"
    [ "$p" = "$d" ] && break
    d="$p"
  done
  return 1
}

ROOT="$(find_root)" || {
  echo "Error: 未找到项目根（从当前目录向上未发现 .egv/manifest.json 或 CLAUDE.md）" >&2
  exit 1
}
cd "$ROOT"

GUARD_CFG="$ROOT/.egv/guard-config.json"
if [ ! -f "$GUARD_CFG" ]; then
  GUARD_CFG="$SCRIPT_DIR/../project-harness/guard-config.json"
fi

FAILED=0
step() { printf '\n==> %s\n' "$1"; }
py() {
  if command -v uv >/dev/null 2>&1; then
    uv run --no-project python "$@"
  elif command -v python3 >/dev/null 2>&1; then
    python3 "$@"
  elif command -v python >/dev/null 2>&1; then
    python "$@"
  else
    echo "Error: no Python interpreter found (tried uv, python3, python)" >&2
    return 127
  fi
}

read_cov_cfg() {
  py - "$GUARD_CFG" <<'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        cov = json.load(f).get("coverage") or {}
    print(cov.get("target", ""))
    print(cov.get("fail_under", 80))
    print(cov.get("required", False))
    print(cov.get("report_file", ""))
    for pat in cov.get("omit", []):
        print(pat)
except Exception:
    print("")
    print(80)
    print(False)
    print("")
PYEOF
}
read_test_cmd() {
  py - "$GUARD_CFG" <<'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        test = json.load(f).get("test") or {}
    for part in test.get("command") or []:
        print(part)
except Exception:
    pass
PYEOF
}
read_project_type() {
  py - "$GUARD_CFG" <<'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        print(json.load(f).get("project_type", "greenfield"))
except Exception:
    print("greenfield")
PYEOF
}
read_e2e_required() {
  py - "$GUARD_CFG" <<'PYEOF'
import json, sys
try:
    with open(sys.argv[1], encoding="utf-8") as f:
        e2e = json.load(f).get("e2e") or {}
    print(e2e.get("required", False))
except Exception:
    print(False)
PYEOF
}

step "1/3 SI 校验（verify-instruction-files）"
PROJECT_TYPE="$(read_project_type)"
if [ "$PROJECT_TYPE" = "brownfield" ]; then
  echo "project_type=brownfield：SI-03 根契约意图条数失败降级为 WARN"
  EGV_SI_BROWNFIELD=1 py "$SCRIPT_DIR/verify-instruction-files.py" || FAILED=1
else
  py "$SCRIPT_DIR/verify-instruction-files.py" || FAILED=1
fi

step "2/3 全量测试（tests/ 全层 + 覆盖率门槛）"
TEST_CMD=()
while IFS= read -r line; do
  line="${line%$'\r'}"
  [ -n "$line" ] && TEST_CMD+=("$line")
done < <(read_test_cmd)

COV_TARGET=""
COV_THRESHOLD=80
COV_REQUIRED=False
COV_REPORT_FILE=""
COV_OMIT=()
COV_ARGS=()
COV_CFG=""
if cfg_lines="$(read_cov_cfg)"; then
  COV_TARGET="$(sed -n '1p' <<<"$cfg_lines")"
  COV_THRESHOLD="$(sed -n '2p' <<<"$cfg_lines")"
  COV_REQUIRED="$(sed -n '3p' <<<"$cfg_lines")"
  COV_REPORT_FILE="$(sed -n '4p' <<<"$cfg_lines")"
  while IFS= read -r line; do
    [ -n "$line" ] && COV_OMIT+=("$line")
  done < <(sed -n '5,$p' <<<"$cfg_lines")
fi

if [ "$COV_REQUIRED" = "True" ] && { [ -z "$COV_TARGET" ] || [ ! -e "$COV_TARGET" ]; }; then
  echo "ERROR: coverage.required=true 但 coverage.target 未配置或路径不存在：'$COV_TARGET'" >&2
  FAILED=1
fi

if [ "${#TEST_CMD[@]}" -gt 0 ]; then
  echo "自定义测试命令：${TEST_CMD[*]}"
  EGV_GATE_INNER=1 "${TEST_CMD[@]}" || FAILED=1
  if [ -n "$COV_REPORT_FILE" ]; then
    if [ -f "$COV_REPORT_FILE" ]; then
      echo "覆盖率产物已落位：$COV_REPORT_FILE"
    else
      echo "ERROR: coverage.report_file 已配置但文件不存在：$COV_REPORT_FILE" >&2
      FAILED=1
    fi
  fi
  echo "模板同步检查（独立执行）"
  py "$SCRIPT_DIR/../org-harness/templates-test/sync-test/test_templates_sync.py" || FAILED=1
else
  if [ -n "$COV_TARGET" ] && [ -e "$COV_TARGET" ]; then
    COV_CFG="$(mktemp)"
    {
      echo "[run]"
      echo "omit ="
      for pat in "${COV_OMIT[@]}"; do
        echo "    $pat"
      done
    } > "$COV_CFG"
    COV_ARGS+=(--cov-config="$COV_CFG" --cov="$COV_TARGET" --cov-branch
      --cov-fail-under="$COV_THRESHOLD"
      --cov-report=term --cov-report=xml:artifacts/evidences/test/coverage.xml)
    echo "覆盖率门槛：target=$COV_TARGET fail_under=$COV_THRESHOLD"
  else
    echo "WARN: 未配置覆盖率目标（guard-config.json coverage.target），跳过覆盖率门槛"
  fi
  EGV_GATE_INNER=1 py -m pytest tests/ -q "${COV_ARGS[@]}" || FAILED=1
  [ -n "$COV_CFG" ] && rm -f "$COV_CFG"
fi

step "3/3 E2E 用例格式校验（validate-e2e-cases）"
E2E_REQUIRED="$(read_e2e_required)"
if [ ! -d tests/e2e ]; then
  if [ "$E2E_REQUIRED" = "True" ]; then
    echo "ERROR: e2e.required=true 但 tests/e2e/ 不存在" >&2
    FAILED=1
  else
    echo "WARN: tests/e2e/ 尚未懒落位，跳过 E2E 用例格式校验"
  fi
else
  py "$SCRIPT_DIR/validate_e2e_cases.py" tests/e2e/ || FAILED=1
fi

if [ "$FAILED" -ne 0 ]; then
  echo "" >&2
  echo "交付闸口：存在失败项，按 §2.8 不得进入 delivery" >&2
  exit 1
fi
echo ""
echo "交付闸口：全部通过"
