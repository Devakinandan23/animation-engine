# NoCodeHack animation engine - Windows installer.
# Run from the repo folder:  powershell -ExecutionPolicy Bypass -File install.ps1
$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
Set-Location $root

# 1. Python 3.10+
$py = $null
foreach ($c in @('py -3', 'python', 'python3')) {
    $exe, $arg = $c.Split(' ')
    $argsPy = @(if ($arg) { $arg })
    if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
    $v = & $exe @argsPy -c "import sys;print(sys.version_info>=(3,10))" 2>$null
    if ($v -eq 'True') { $py = $c; break }
}
if (-not $py) {
    Write-Host 'FAIL  Python 3.10 or newer not found. Install it from https://www.python.org/downloads/ (tick "Add to PATH") or: winget install Python.Python.3.12'
    exit 1
}
Write-Host "OK    Python: $py"

# 2. Private environment + packages
$venvPy = Join-Path $root '.venv\Scripts\python.exe'
if (-not (Test-Path $venvPy)) {
    & $exe @argsPy -m venv (Join-Path $root '.venv')
    if ($LASTEXITCODE) { Write-Host 'FAIL  could not create .venv'; exit 1 }
}
& $venvPy -m pip install --disable-pip-version-check -q --upgrade pip
& $venvPy -m pip install --disable-pip-version-check -q -r (Join-Path $root 'requirements.txt')
if ($LASTEXITCODE) { Write-Host 'FAIL  pip install -r requirements.txt'; exit 1 }
Write-Host 'OK    packages installed in .venv'

# 3. Key file (never committed)
$envFile = Join-Path $root '.env'
if (-not (Test-Path $envFile)) { Copy-Item (Join-Path $root '.env.example') $envFile }

# 4. Register the skill for Claude Code and Codex
$src = Join-Path $root '.claude\skills\animation-engine'
$skillHome = if ($env:ANIMATION_SKILL_HOME) { $env:ANIMATION_SKILL_HOME } else { $HOME }
$claudeHome = if ($env:CLAUDE_CONFIG_DIR -and -not $env:ANIMATION_SKILL_HOME) { $env:CLAUDE_CONFIG_DIR } else { "$skillHome\.claude" }
foreach ($base in @("$claudeHome\skills", "$skillHome\.agents\skills")) {
    $dst = Join-Path $base 'animation-engine'
    New-Item -ItemType Directory -Force $dst | Out-Null
    if ($dst -eq (Join-Path $root ".agents\skills\animation-engine") -or $src -eq $dst) { continue }
    Copy-Item (Join-Path $src 'SKILL.md') $dst -Force
    [IO.File]::WriteAllText((Join-Path $dst 'engine-root.txt'), "$root`n$venvPy`n")
    Write-Host "OK    skill registered: $dst"
}

# 5. Setup check (Python, GPU, FFmpeg, ElevenLabs key)
& $venvPy -m engine doctor
$code = $LASTEXITCODE
Write-Host ''
Write-Host 'Next: in Claude Code type /animation-engine   |   in Codex say: use the animation-engine skill'
exit $code
