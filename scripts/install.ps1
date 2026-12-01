param(
  [string]$Destination = (Join-Path $HOME ".agents\skills\robot-payload-cad"),
  [string]$Workspace = ".",
  [switch]$SkipRuntime,
  [switch]$SkipDesktopApps,
  [switch]$SkipOptional,
  [switch]$SkipMcpRegistration
)
$ErrorActionPreference="Stop"
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$WorkspaceRoot=(Resolve-Path $Workspace).Path
New-Item -ItemType Directory -Force $Destination | Out-Null
$Excluded=@(".git",".venv",".robot-payload-cad","artifacts","__pycache__")
Get-ChildItem -LiteralPath $RepoRoot -Force | Where-Object { $Excluded -notcontains $_.Name } |
  ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $Destination -Recurse -Force }
Write-Host "Agent Skill installed to: $Destination"

if (-not $SkipRuntime) {
  $SetupArgs=@("-Workspace",$WorkspaceRoot)
  if ($SkipDesktopApps) { $SetupArgs += "-SkipDesktopApps" }
  if ($SkipOptional) { $SetupArgs += "-SkipOptional" }
  & (Join-Path $RepoRoot "scripts\setup.ps1") @SetupArgs
  if ($LASTEXITCODE -ne 0) { throw "Runtime setup failed." }
}

if (-not $SkipRuntime -and -not $SkipMcpRegistration) {
  $EnvRoot=Join-Path $WorkspaceRoot ".robot-payload-cad"
  $Py=Join-Path $EnvRoot ".venv\Scripts\python.exe"
  $Uv=Join-Path $EnvRoot ".venv\Scripts\uv.exe"
  if (-not (Test-Path $Py)) { throw "Provisioned Python runtime not found: $Py" }
  if (-not (Test-Path $Uv)) { throw "uv executable not found: $Uv" }
  $Register=Join-Path $Destination "scripts\register_mcp.py"
  $Server=Join-Path $Destination "mcp_server\server.py"
  & $Py $Register --python $Py --server $Server --uv $Uv --runtime-dir $EnvRoot
  if ($LASTEXITCODE -ne 0) { throw "MCP installation/registration failed." }
}

Write-Host "Refresh the current agent's Skill discovery."
Write-Host "Skill name: robot-payload-cad"
Write-Host "Runtime: $(Join-Path $WorkspaceRoot '.robot-payload-cad')"
Write-Host "If no MCP host was auto-detected, use the generated mcp-config.json to register both local tools."
