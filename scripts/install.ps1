param(
  [string]$Destination = (Join-Path $HOME ".agents\skills\robot-payload-cad-skill"),
  [string]$Workspace = ".",
  [switch]$SkipRuntime
)
$ErrorActionPreference="Stop"
$RepoRoot=(Resolve-Path (Join-Path $PSScriptRoot "..")).Path
New-Item -ItemType Directory -Force $Destination | Out-Null
$Excluded=@(".git",".venv",".robot-payload-cad-skill","artifacts","__pycache__")
Get-ChildItem -LiteralPath $RepoRoot -Force | Where-Object { $Excluded -notcontains $_.Name } |
  ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination $Destination -Recurse -Force }
Write-Host "Skill installed to: $Destination"
if (-not $SkipRuntime) {
  & (Join-Path $RepoRoot "scripts\setup.ps1") -Workspace $Workspace
  if ($LASTEXITCODE -ne 0) { throw "Runtime setup failed." }
}
Write-Host "Refresh the current agent's Skill discovery. Skill name: robot-payload-cad-skill"
