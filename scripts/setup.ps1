param(
  [string]$Workspace=".",
  [switch]$SkipDesktopApps,
  [switch]$SkipOptional
)
$ErrorActionPreference="Stop"
$Root=(Resolve-Path $Workspace).Path
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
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
& $Py -m pip install -r (Join-Path $RepoRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Core CAD/simulation/MCP dependency installation failed." }

# Optional capabilities improve the loop but have platform-specific wheels.
if (-not $SkipOptional) {
  & $Py -m pip install ocp-vscode
  if ($LASTEXITCODE -ne 0) { Write-Warning "OCP viewer integration unavailable. FreeCAD/STEP preview remains available." }
  & $Py -m pip install coacd
  if ($LASTEXITCODE -ne 0) { Write-Warning "CoACD unavailable for this platform/Python. Use conservative primitive or verified convex collision proxies." }
}

& $Py -c "import build123d, mujoco, numpy, scipy, trimesh, yaml, matplotlib, pypdf, uv, mcp; from mcp.server import MCPServer; print('CAD, MuJoCo, reporting and MCP imports: OK')"
if ($LASTEXITCODE -ne 0) { throw "Runtime import check failed." }
& $Py -c "import runpy; runpy.run_path(r'$RepoRoot\mcp_server\server.py', run_name='mcp_server_import_check'); print('Robot Payload MCP server import: OK')"
if ($LASTEXITCODE -ne 0) { throw "Local MCP server import check failed." }

if (-not $SkipDesktopApps) {
  if (-not (Get-Command FreeCAD.exe -ErrorAction SilentlyContinue) -and (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "Installing FreeCAD for STEP review..."
    winget install --id FreeCAD.FreeCAD --exact --silent --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { Write-Warning "FreeCAD install failed. Install from https://www.freecad.org/downloads.php if STEP desktop review is needed." }
  }
  if (-not (Get-Command OrcaSlicer.exe -ErrorAction SilentlyContinue) -and (Get-Command winget -ErrorAction SilentlyContinue)) {
    Write-Host "Installing OrcaSlicer for print/layer preview..."
    winget install --id SoftFever.OrcaSlicer --exact --silent --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { Write-Warning "OrcaSlicer install failed. Install from https://github.com/OrcaSlicer/OrcaSlicer/releases if print preview is needed." }
  }
}

Write-Host "Runtime ready: $Venv"
& $Py (Join-Path $PSScriptRoot "preflight.py") --root $Root --json
