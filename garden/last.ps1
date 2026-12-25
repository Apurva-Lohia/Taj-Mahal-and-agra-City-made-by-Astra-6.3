$ErrorActionPreference='Stop'
$blender="C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
$project=Join-Path $PSScriptRoot 'Garden master.blend'
$river=Join-Path (Split-Path -Parent $PSScriptRoot) 'yamuna\stone.blend'
Add-Type -AssemblyName System.Windows.Forms
function Wait-ForRenderPower {
    if ([System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Offline' -and [System.Windows.Forms.SystemInformation]::PowerStatus.BatteryLifePercent -lt .09){
        Write-Output "Waiting for external power"
        while ([System.Windows.Forms.SystemInformation]::PowerStatus.PowerLineStatus -eq 'Offline' -and [System.Windows.Forms.SystemInformation]::PowerStatus.BatteryLifePercent -lt .09){
            Start-Sleep -Seconds 15
        }
    }
}
function Invoke-AgraRender([string]$file,[string]$task,[string[]]$params) {
    Wait-ForRenderPower
    & $blender -b --factory-startup -noaudio $file --python-exit-code 1 -P (Join-Path $PSScriptRoot $task) -- @params
    if ($LASTEXITCODE -ne 0){throw "$task failed"}
}
function Write-AgraClip([string]$name){
    Wait-ForRenderPower
    & python (Join-Path $PSScriptRoot 'encode.py') $name
    if($LASTEXITCODE -ne 0){throw "Error encoding $name"}
}
if ((Get-ChildItem -LiteralPath (Join-Path $PSScriptRoot 'frames') -Filter 'film_*.png').Count -lt 508) {
    Invoke-AgraRender $project "lastframes.py" @("20","239")
}
Write-AgraClip "Gate"
Write-AgraClip "Trilogy"
Invoke-AgraRender $project "screening.py" @("--publish")
$film=Join-Path (Split-Path -Parent $PSScriptRoot) "outputs\Agra - The Garden of Paradise.blend"
Invoke-AgraRender $film "review.py" @("check")
Write-Output "All three scenes rendered and packaged."
