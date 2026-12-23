# FDG Knowledge Repository — daily sync
#
# Runs once a day from Windows Task Scheduler. Keeps the main checkout
# in step with origin/main on GitHub. Conservative on purpose:
#
#   - never force-pushes, never rewrites history
#   - fast-forward pull only; aborts on a divergence or a conflict
#   - refuses to pull or push while there are uncommitted changes
#   - refuses to touch any branch other than main
#   - pushes only the commits the user themself made (git push origin main)
#
# Logs every run to %LOCALAPPDATA%\FDG\sync-daily.log so the user can
# see what happened. Exits non-zero on anything the user needs to fix.

$ErrorActionPreference = 'Stop'
$repo = 'C:\Users\FraNc!s\Documents\Obsidian\FDG Knowledge Repository'
$git  = 'C:\Program Files\Git\cmd\git.exe'
$logDir = Join-Path $env:LOCALAPPDATA 'FDG'
$logFile = Join-Path $logDir 'sync-daily.log'

if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir -Force | Out-Null }

function Write-Log($msg) {
    $stamp = (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
    Add-Content -Path $logFile -Value "[$stamp] $msg" -Encoding utf8
}

function Fail($msg) {
    Write-Log "FAIL: $msg"
    exit 1
}

Write-Log '--- sync start ---'

if (-not (Test-Path $git))  { Fail "git not found at $git" }
if (-not (Test-Path $repo)) { Fail "repo not found at $repo" }

Set-Location $repo

# Only operate on main.
$branch = & $git rev-parse --abbrev-ref HEAD 2>&1
if ($LASTEXITCODE -ne 0) { Fail "git rev-parse failed: $branch" }
if ($branch.Trim() -ne 'main') {
    Write-Log "skip: current branch is '$($branch.Trim())', not main"
    exit 0
}

# Refuse to sync while there are uncommitted changes.
$status = & $git status --porcelain 2>&1
if ($LASTEXITCODE -ne 0) { Fail "git status failed: $status" }
if ($status) {
    Write-Log "skip: uncommitted changes on main"
    exit 0
}

# Fetch origin.
$fetch = & $git fetch origin main 2>&1
if ($LASTEXITCODE -ne 0) { Fail "git fetch failed: $fetch" }

# Compare local main with origin/main.
$ahead  = (& $git rev-list --count origin/main..HEAD 2>&1).Trim()
$behind = (& $git rev-list --count HEAD..origin/main 2>&1).Trim()
Write-Log "ahead=$ahead behind=$behind"

if ($behind -gt 0 -and $ahead -gt 0) {
    Write-Log "skip: main has diverged (ahead $ahead, behind $behind). Resolve manually."
    exit 0
}

if ($behind -gt 0) {
    $pull = & $git pull --ff-only origin main 2>&1
    if ($LASTEXITCODE -ne 0) { Fail "ff-only pull failed: $pull" }
    Write-Log "pulled $behind commit(s) from origin/main"
}

if ($ahead -gt 0) {
    # Never --force, never --force-with-lease from this script.
    $push = & $git push origin main 2>&1
    if ($LASTEXITCODE -ne 0) { Fail "push failed: $push" }
    Write-Log "pushed $ahead commit(s) to origin/main"
}

if ($behind -eq 0 -and $ahead -eq 0) { Write-Log "already in sync" }

Write-Log '--- sync done ---'
