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

# Prefer Python 3.12; use 3.11 when that is the available supported runtime.
$PythonExe=$null
$PythonArgs=@()
$PythonLauncher=Get-Command py -ErrorAction SilentlyContinue
if ($PythonLauncher) {
  & py -3.12 --version *> $null
  if ($LASTEXITCODE -eq 0) { $PythonExe="py"; $PythonArgs=@("-3.12") }
  else {
    & py -3.11 --version *> $null
    if ($LASTEXITCODE -eq 0) { $PythonExe="py"; $PythonArgs=@("-3.11") }
  }
}
if (-not $PythonExe) {
  $PythonCommand=Get-Command python -ErrorAction SilentlyContinue
  if ($PythonCommand) {
    $Version=& $PythonCommand.Source -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')"
    if ($Version -in @("3.11","3.12")) { $PythonExe=$PythonCommand.Source }
  }
}
if (-not $PythonExe -and (Get-Command winget -ErrorAction SilentlyContinue)) {
  Write-Host "Python 3.12 is missing. Attempting installation with Windows Package Manager..."
  winget install --id Python.Python.3.12 --exact --silent --accept-package-agreements --accept-source-agreements
  Start-Sleep -Seconds 3
  $PythonLauncher=Get-Command py -ErrorAction SilentlyContinue
  if ($PythonLauncher) {
    & py -3.12 --version *> $null
    if ($LASTEXITCODE -eq 0) { $PythonExe="py"; $PythonArgs=@("-3.12") }
  }
}
if (-not $PythonExe) {
  throw "Python 3.12 or 3.11 is required. Automatic installation was unavailable; install Python with the OS package manager and rerun."
}

if (-not (Test-Path (Join-Path $Venv "Scripts\python.exe"))) {
  & $PythonExe @PythonArgs -m venv $Venv
  if ($LASTEXITCODE -ne 0) { throw "Could not create the private Python environment." }
}
$Py=Join-Path $Venv "Scripts\python.exe"
& $Py -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }
& $Py -m pip install -r (Join-Path $RepoRoot "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Core CAD/simulation dependency installation failed." }

# Optional capabilities improve the workflow but have platform-specific wheels.
if (-not $SkipOptional) {
  & $Py -m pip install ocp-vscode
  if ($LASTEXITCODE -ne 0) { Write-Warning "OCP viewer integration unavailable. FreeCAD/STEP preview remains available." }
  & $Py -m pip install coacd
  if ($LASTEXITCODE -ne 0) { Write-Warning "CoACD unavailable for this platform/Python. Use conservative primitive or verified convex collision proxies." }
}

& $Py -c "import build123d, mujoco, numpy, scipy, trimesh, yaml, matplotlib, pypdf, uv; print('CAD, MuJoCo, mesh and reporting imports: OK')"
if ($LASTEXITCODE -ne 0) { throw "Runtime import check failed." }

# Cache both external MCP packages in isolated uv tool environments.
$Uv=Join-Path $Venv "Scripts\uv.exe"
if (-not (Test-Path $Uv)) { throw "uv executable not found in the provisioned Python environment." }
if (Test-Path $Uv) {
  & $Uv tool run --python 3.12 build123d-mcp@latest --version
  if ($LASTEXITCODE -ne 0) { Write-Warning "build123d-mcp package preflight failed. See https://github.com/pzfreo/build123d-mcp." }

  # The general MuJoCo MCP currently uses the MCP v1 FastMCP API.
  # Keep it isolated with mcp<2; build123d-mcp has its own MCP v2 environment.
  $PreviousNoRender=$env:MUJOCO_MCP_NO_RENDER
  $env:MUJOCO_MCP_NO_RENDER="1"
  & $Uv tool run --python 3.12 --with "mcp<2" --from "git+https://github.com/Rongxuan-Zhou/mujoco-mcp-server" mujoco-mcp --help
  if ($null -eq $PreviousNoRender) { Remove-Item Env:MUJOCO_MCP_NO_RENDER -ErrorAction SilentlyContinue } else { $env:MUJOCO_MCP_NO_RENDER=$PreviousNoRender }
  if ($LASTEXITCODE -ne 0) { Write-Warning "MuJoCo MCP package preflight failed. See references/mcp-integrations.md." }

  & $Py (Join-Path $PSScriptRoot "write_mcp_config.py") --uv $Uv --output (Join-Path $EnvRoot "mcp-config.json") --python-version 3.12
  if ($LASTEXITCODE -ne 0) { throw "Could not write MCP config fragment." }
}

if (-not $SkipDesktopApps) {
  $Winget=Get-Command winget -ErrorAction SilentlyContinue
  if ($Winget) {
    $FreeCADInstalled = (winget list --id FreeCAD.FreeCAD --exact 2>$null | Out-String) -match "FreeCAD"
    if (-not $FreeCADInstalled) {
      Write-Host "Installing FreeCAD for STEP inspection..."
      winget install --id FreeCAD.FreeCAD --exact --silent --accept-package-agreements --accept-source-agreements
      if ($LASTEXITCODE -ne 0) { Write-Warning "FreeCAD install failed. Install from https://www.freecad.org/downloads.php if STEP desktop review is needed." }
    }
    $OrcaInstalled = (winget list --id SoftFever.OrcaSlicer --exact 2>$null | Out-String) -match "OrcaSlicer"
    if (-not $OrcaInstalled) {
      Write-Host "Installing OrcaSlicer for print/layer preview..."
      winget install --id SoftFever.OrcaSlicer --exact --silent --accept-package-agreements --accept-source-agreements
      if ($LASTEXITCODE -ne 0) { Write-Warning "OrcaSlicer install failed. Install from https://github.com/OrcaSlicer/OrcaSlicer/releases if print preview is needed." }
    }
  } else {
    Write-Warning "winget is unavailable; FreeCAD and OrcaSlicer were not auto-installed."
  }
}

Write-Host "Runtime ready: $Venv"
& $Py (Join-Path $PSScriptRoot "preflight.py") --root $Root --json
