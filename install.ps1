#Requires -Version 5.1
$ErrorActionPreference = "Stop"

$RepoUrl = if ($env:EGV_GIT_URL) { $env:EGV_GIT_URL } else { "https://github.com/zykgithub1/egv-std.git" }
$Branch  = if ($env:EGV_GIT_BRANCH) { $env:EGV_GIT_BRANCH } else { "main" }
$EgvHome = if ($env:EGV_HOME) { $env:EGV_HOME } else { Join-Path $env:USERPROFILE ".egv-std" }

Write-Host "==> 安装 egv-std 到 $EgvHome"

if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    throw "未找到 git，请先安装 Git for Windows 后重试。"
}

$hasPy = $false
if (Get-Command uv -ErrorAction SilentlyContinue) {
    uv run --no-project python -c "import sys; assert sys.version_info >= (3, 10)" 2>$null
    if ($LASTEXITCODE -eq 0) { $hasPy = $true }
}
if (-not $hasPy) {
    foreach ($cmd in @("python3", "python")) {
        $info = Get-Command $cmd -ErrorAction SilentlyContinue
        if ($info -and ($info.Source -notmatch "WindowsApps")) {
            & $info.Source -c "import sys; assert sys.version_info >= (3, 10)" 2>$null
            if ($LASTEXITCODE -eq 0) { $hasPy = $true; break }
        }
    }
}
if (-not $hasPy) {
    throw "未找到可用的 uv 或 Python 3.10+ 运行时，请先安装 uv (https://docs.astral.sh/uv/) 或 Python 3.10+。"
}

if (Test-Path (Join-Path $EgvHome ".git")) {
    Write-Host "==> 检测到已有安装，拉取最新版本..."
    git -C $EgvHome pull --ff-only origin $Branch
} elseif (Test-Path $EgvHome) {
    $items = Get-ChildItem -Force $EgvHome
    if ($items.Count -gt 0) {
        throw "目标目录 $EgvHome 已存在且非空（非 Git 仓库），已中止以防覆盖现有文件。"
    }
    git clone --branch $Branch $RepoUrl $EgvHome
} else {
    git clone --branch $Branch $RepoUrl $EgvHome
}

# 幂等写入用户级 PATH
$userPath = [Environment]::GetEnvironmentVariable("Path", "User")
$segments = if ($userPath) { $userPath.Split(";") | Where-Object { $_ -ne "" } } else { @() }
$normHome = $EgvHome.TrimEnd("\").ToLowerInvariant()
$exists = $false
foreach ($s in $segments) {
    if ($s.TrimEnd("\").ToLowerInvariant() -eq $normHome) { $exists = $true; break }
}
if (-not $exists) {
    $newUserPath = if ($userPath) { "$userPath;$EgvHome" } else { $EgvHome }
    [Environment]::SetEnvironmentVariable("Path", $newUserPath, "User")
    Write-Host "==> 已将 $EgvHome 加入用户 PATH"
}

if ($env:Path -notlike "*$EgvHome*") {
    $env:Path = "$EgvHome;$env:Path"
}

& (Join-Path $EgvHome "egv.cmd") --version
Write-Host ""
Write-Host "安装完成！现在可以进入任意项目根目录执行：egv init"
Write-Host "（如需在已打开的其他终端窗口使用 egv，请重开该终端）"
