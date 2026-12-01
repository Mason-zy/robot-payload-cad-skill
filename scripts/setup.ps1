param(
  [string]$Workspace = ".",
  [switch]$WithViewer
)
$ErrorActionPreference = "Stop"
$Root = (Resolve-Path $Workspace).Path
$EnvDir = Join-Path $Root ".robot-payload-cad"
$Venv = Join-Path $EnvDir ".venv"
New-Item -ItemType Directory -Force $EnvDir | Out-Null
if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
  py -3.12 -m venv $Venv
  if ($LASTEXITCODE -ne 0) { throw "Could not create Python 3.12 venv. Install Python 3.12 or pass an existing Python strategy." }
}
$Py = Join-Path $Venv "Scripts\python.exe"
& $Py -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }
& $Py -m pip install build123d mujoco trimesh pyyaml
if ($LASTEXITCODE -ne 0) { throw "Dependency installation failed" }
if ($WithViewer) {
  Write-Host "Optional viewer installation is intentionally not automated: choose FreeCAD or a build123d-compatible viewer after checking current package guidance."
}
Write-Host "Environment ready: $Venv"
& $Py (Join-Path $PSScriptRoot "preflight.py") --root $Root
