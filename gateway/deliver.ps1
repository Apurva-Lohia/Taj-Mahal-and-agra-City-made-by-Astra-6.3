$ErrorActionPreference="Stop"
$blender="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$shoot=Join-Path $PSScriptRoot "original-shoot.blend"
$project=Join-Path (Split-Path -Parent $PSScriptRoot) "outputs\Agra 02 - Through the Great Gate.blend"
$frames=Join-Path $PSScriptRoot "frames"
if ((Get-ChildItem -LiteralPath $frames -File -Filter 'film_*.png').Count -ne 240){throw "Incomplete render"}
& (Join-Path $PSScriptRoot "grade.ps1") -Mode film
if($LASTEXITCODE -ne 0){throw "Encoder failure"}
& $blender --background --factory-startup -noaudio $shoot --python-exit-code 1 -P (Join-Path $PSScriptRoot "screening.py") -- --publish
if ($LASTEXITCODE -ne 0){throw "Error while building preview"}
& $blender --background --factory-startup -noaudio $project --python-exit-code 1 -P (Join-Path $PSScriptRoot "check_preview.py") -- --publish
if ($LASTEXITCODE -ne 0){throw "Error while checking preview"}
python (Join-Path $PSScriptRoot "audit.py")
if ($LASTEXITCODE -ne 0){throw "Check movie timing"}
python (Join-Path $PSScriptRoot "temporal.py")
if ($LASTEXITCODE -ne 0){throw "Check garden motion"}
& (Join-Path $PSScriptRoot "continuous.ps1")
if($LASTEXITCODE -ne 0){throw "Continuous edition failed"}
python (Join-Path $PSScriptRoot "audit.py") both
if ($LASTEXITCODE -ne 0){throw "Check reel timing"}
Write-Output "Film, preview, project and reel complete"
