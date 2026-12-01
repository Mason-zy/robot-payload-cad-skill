param([string]$Workspace=".")
$ErrorActionPreference="Stop"
$Root=(Resolve-Path $Workspace).Path
$EnvRoot=Join-Path $Root ".robot-payload-cad"
$Venv=Join-Path $EnvRoot ".venv"
New-Item -ItemType Directory -Force $EnvRoot | Out-Null

$PythonLauncher=Get-Command py -ErrorAction SilentlyContinue
if (-not $PythonLauncher) { throw "Python launcher 'py' not found. Install Python 3.12 or 3.11, then rerun." }
if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
  & py -3.12 -m venv $Venv
  if ($LASTEXITCODE -ne 0) {
    & py -3.11 -m venv $Venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create venv with Python 3.12 or 3.11." }
  }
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
