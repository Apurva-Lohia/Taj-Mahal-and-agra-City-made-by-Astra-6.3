# Run in this project's directory to resume the Cycles sequence and package the film.
param([switch]$Resume, [switch]$Still)
$ErrorActionPreference="Stop"
$blender="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$shoot=Join-Path $PSScriptRoot "original-shoot.blend"
$project=Join-Path (Split-Path -Parent $PSScriptRoot) "outputs\Yamuna - First Crossing.blend"
$frames=Join-Path $PSScriptRoot "frames"
function Invoke-ShotProcess([string]$InputProject,[string]$PyFile,[string[]]$Options) {
    & $blender --background --factory-startup -noaudio $InputProject --python-exit-code 1 -P (Join-Path $PSScriptRoot $PyFile) -- @Options
    if ($LASTEXITCODE -ne 0){throw "Blender failed on $PyFile"}
}
if ($Resume){
    Invoke-ShotProcess $shoot "render.py" @("1","240")
}
if ($Still) {
    Invoke-ShotProcess $shoot "render.py" @("still")
    & (Join-Path $PSScriptRoot "grade.ps1") -Mode still
    if ($LASTEXITCODE -ne 0){throw 'Still processing failed'}
    return
}
if ((Get-ChildItem $frames -File -Filter 'film_*.png').Count -ne 240){throw "Incomplete render. Run with -Resume to finish."}
& (Join-Path $PSScriptRoot "grade.ps1") -Mode film
if($LASTEXITCODE -ne 0){throw "Encoder failure"}
python (Join-Path $PSScriptRoot "audit.py")
if($LASTEXITCODE -ne 0){throw "Please check video continuity"}
Invoke-ShotProcess $shoot "screening.py" @("--publish")
Invoke-ShotProcess $project "check_preview.py" @("review")
