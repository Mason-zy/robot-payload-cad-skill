param(
  [string]$Destination = (Join-Path $HOME ".agents\skills\robot-payload-cad"),
  [string]$Workspace = ".",
  [switch]$SkipRuntime,
  [switch]$SkipDesktopApps,
  [switch]$SkipOptional
)
$ErrorActionPreference="Stop"
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
$WorkspaceRoot=(Resolve-Path $Workspace).Path
New-Item -ItemType Directory -Force $Destination | Out-Null
$Destination=(Resolve-Path $Destination).Path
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

Write-Host ""
Write-Host "Skill name: robot-payload-cad"
Write-Host "Runtime: $(Join-Path $WorkspaceRoot '.robot-payload-cad')"
if (-not $SkipRuntime) {
  Write-Host "MCP config fragment: $(Join-Path $WorkspaceRoot '.robot-payload-cad\mcp-config.json')"
  Write-Host "Register both MCP entries using the current agent host's documented configuration method, then reload and verify the tools."
}
Write-Host "Refresh the current agent's Skill discovery."
