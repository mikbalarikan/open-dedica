param(
 [Parameter(Mandatory=$true)][ValidateSet('B1','A2','A3')][string]$Code,
 [Parameter(Mandatory=$true)][string]$Harness,
 [Parameter(Mandatory=$true)][string]$NxBin,
 [Parameter(Mandatory=$true)][string]$Output
)
$ErrorActionPreference='Stop'
$Output=[System.IO.Path]::GetFullPath($Output)
$Folder=Join-Path $Output $Code
$InputDir=Join-Path (Split-Path $PSScriptRoot) "inputs\$Code"
if(Test-Path -LiteralPath $Folder){throw "Use a new destination"}
$env:NXH_DIR=Join-Path $Harness 'skills\nx-journal-core\scripts'
$env:CURVEKIT_DIR=Join-Path $Harness 'skills\nx-curves-and-sketches\scripts'
$Runner=Join-Path $env:NXH_DIR 'run_journal.ps1'
$env:PYTHONDONTWRITEBYTECODE='1'
$env:TEMP=Join-Path $Folder '_tmp'
$env:TMP=$env:TEMP
$env:UGII_TMP_DIR=$env:TEMP
New-Item -ItemType Directory -Path $Folder,$env:TEMP | Out-Null
foreach ($Phase in 'make','build','reopen') {
 if(Get-Process -Name ugraf,run_journal -ErrorAction SilentlyContinue){throw 'Use a clean NX session'}
 $Journal=Join-Path $PSScriptRoot 'assemble.py'
 $ArgsList=@($Folder,$Phase)
 if ($Phase -eq 'make'){
  $Journal=Join-Path $PSScriptRoot 'build.py'
  $ArgsList=@($Folder,$InputDir,$Phase)
 }
 & $Runner -Script $Journal -JArgs $ArgsList -WorkDir $env:TEMP -TimeoutSec 900 -NxBin $NxBin
 if ($Phase -eq 'make'){
  if((Get-Content "$Folder\state.json" -Raw|ConvertFrom-Json).failed.Count){throw 'Part failure'}
 } elseif ((Get-Content "$Folder\$Phase.json" -Raw|ConvertFrom-Json).result -ne 'PASS') {throw "Failure in $Phase"}
}
Write-Output "Verify exports with python -B source/exchange_check.py $Folder"
