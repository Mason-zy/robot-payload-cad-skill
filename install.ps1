param(
  [string]$SkillHome = "$HOME/.agents/skills",
  [switch]$SkipFreeCAD,
  [switch]$SkipMcpRegistration
)
$ErrorActionPreference = "Stop"
$RepoRoot = $PSScriptRoot
$SkillTarget = Join-Path $SkillHome "robot-payload-cad"
$RuntimeRoot = Join-Path $env:LOCALAPPDATA "robot-payload-cad"
$Venv = Join-Path $RuntimeRoot ".venv"
$Python = Join-Path $Venv "Scripts\python.exe"

function Test-Python312 {
  try { & py -3.12 --version *> $null; return ($LASTEXITCODE -eq 0) } catch { return $false }
}
if (-not (Test-Python312)) {
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    Write-Host "Python 3.12 is missing. Installing it with Windows Package Manager..."
    winget install --id Python.Python.3.12 --exact --silent --accept-package-agreements --accept-source-agreements
    Start-Sleep -Seconds 2
  }
}
if (-not (Test-Python312)) {
  throw "Python 3.12 is required. Install Python 3.12, open a new PowerShell window, and rerun install.ps1."
}

New-Item -ItemType Directory -Force $SkillHome | Out-Null
New-Item -ItemType Directory -Force $RuntimeRoot | Out-Null
New-Item -ItemType Directory -Force $SkillTarget | Out-Null
robocopy $RepoRoot $SkillTarget /E /XD .git .venv __pycache__ artifacts /NFL /NDL /NJH /NJS /NC /NS /NP
if ($LASTEXITCODE -ge 8) { throw "Skill file copy failed (robocopy exit code $LASTEXITCODE)" }
$global:LASTEXITCODE = 0

if (-not (Test-Path $Python)) {
  & py -3.12 -m venv $Venv
  if ($LASTEXITCODE -ne 0) { throw "Could not create the private Python environment." }
}
& $Python -m pip install --upgrade pip
if ($LASTEXITCODE -ne 0) { throw "pip upgrade failed" }
& $Python -m pip install -r (Join-Path $SkillTarget "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "CAD/simulation/MCP dependency installation failed" }

& $Python -c "import build123d, mujoco, trimesh, yaml, mcp; from mcp.server import MCPServer; print('CAD, MuJoCo and MCP imports: OK')"
if ($LASTEXITCODE -ne 0) { throw "Runtime import check failed" }
& $Python -c "import runpy; runpy.run_path(r'$SkillTarget\mcp_server\server.py', run_name='mcp_server_import_check'); print('MCP server import: OK')"
if ($LASTEXITCODE -ne 0) { throw "MCP server import check failed" }

$FreeCADExe = $null
$Candidates = @(
  (Join-Path $env:LOCALAPPDATA "Programs\FreeCAD\bin\FreeCAD.exe"),
  (Join-Path $env:LOCALAPPDATA "Programs\FreeCAD 1.1\bin\FreeCAD.exe"),
  (Join-Path $env:ProgramFiles "FreeCAD 1.1\bin\FreeCAD.exe")
)
foreach ($candidate in $Candidates) { if (Test-Path $candidate) { $FreeCADExe = $candidate; break } }
if (-not $FreeCADExe -and (Get-Command FreeCAD.exe -ErrorAction SilentlyContinue)) {
  $FreeCADExe = (Get-Command FreeCAD.exe).Source
}
if (-not $FreeCADExe -and -not $SkipFreeCAD) {
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    Write-Host "Installing FreeCAD for STEP inspection..."
    winget install --id FreeCAD.FreeCAD --exact --silent --accept-package-agreements --accept-source-agreements
    if ($LASTEXITCODE -ne 0) { Write-Warning "FreeCAD installation did not complete. CAD generation and MuJoCo simulation remain available; install FreeCAD later to inspect STEP interactively." }
  } else {
    Write-Warning "winget is unavailable. FreeCAD was not installed; use another STEP viewer or install FreeCAD from https://www.freecad.org/downloads.php."
  }
}

if (-not $SkipMcpRegistration) {
  & $Python (Join-Path $SkillTarget "scripts\register_mcp.py") --python $Python --server (Join-Path $SkillTarget "mcp_server\server.py") --runtime-dir $RuntimeRoot
  if ($LASTEXITCODE -ne 0) { throw "MCP registration helper failed" }
}

$Manifest = @{
  skill_path = $SkillTarget
  runtime_path = $RuntimeRoot
  python = $Python
  mcp_server = (Join-Path $SkillTarget "mcp_server\server.py")
  freecad_installed = [bool]$FreeCADExe
  mcp_config_fragment = (Join-Path $RuntimeRoot "mcp-config.json")
}
$Manifest | ConvertTo-Json -Depth 5 | Set-Content -Encoding UTF8 (Join-Path $RuntimeRoot "install-manifest.json")
Write-Host ""
Write-Host "Robot Payload CAD installed."
Write-Host "Agent Skill: $SkillTarget"
Write-Host "MCP server:  $($Manifest.mcp_server)"
Write-Host "Runtime:     $RuntimeRoot"
Write-Host "MCP config:  $($Manifest.mcp_config_fragment)"
Write-Host "FreeCAD:     $($Manifest.freecad_installed)"
Write-Host "Restart/reload your agent. If no host was auto-detected, merge the generated mcpServers entry into its MCP configuration."
