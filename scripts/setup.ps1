param([string]$Workspace=".")
$ErrorActionPreference="Stop"
$Root=(Resolve-Path $Workspace).Path
$EnvRoot=Join-Path $Root ".robot-payload-cad"
$Venv=Join-Path $EnvRoot ".venv"
New-Item -ItemType Directory -Force $EnvRoot | Out-Null

$PythonLauncher=Get-Command py -ErrorAction SilentlyContinue
$PythonCommand=Get-Command python -ErrorAction SilentlyContinue
if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
  $Created=$false
  if ($PythonLauncher) {
    & py -3.12 -m venv $Venv
    if ($LASTEXITCODE -eq 0) { $Created=$true }
    if (-not $Created) {
      & py -3.11 -m venv $Venv
      if ($LASTEXITCODE -eq 0) { $Created=$true }
    }
  }
  if (-not $Created -and $PythonCommand) {
    $Version=& python -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
    if ($Version -in @("3.11","3.12")) {
      & python -m venv $Venv
      if ($LASTEXITCODE -eq 0) { $Created=$true }
    }
  }
  if (-not $Created) { throw "Python 3.11 or 3.12 is required. Install it and rerun this script." }
}
$Py=Join-Path $Venv "Scripts\python.exe"
& $Py -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }

# Required local closure: parametric CAD, physics, numerical work, mesh handling, config and reports.
& $Py -m pip install build123d mujoco numpy scipy trimesh pyyaml matplotlib uv
if ($LASTEXITCODE -ne 0) { throw "Core CAD/simulation dependency installation failed." }

# Optional integrations: install when compatible; do not block the core workflow if a wheel is unavailable.
& $Py -m pip install coacd
if ($LASTEXITCODE -ne 0) { Write-Warning "CoACD is unavailable for this platform/Python. Use verified primitive or convex collision proxies." }
& $Py -m pip install ocp-vscode
if ($LASTEXITCODE -ne 0) { Write-Warning "OCP-VSCode preview integration was not installed. STEP export and FreeCAD remain available." }

Write-Host "Runtime ready: $Venv"
& $Py (Join-Path $PSScriptRoot "preflight.py") --root $Root --json
