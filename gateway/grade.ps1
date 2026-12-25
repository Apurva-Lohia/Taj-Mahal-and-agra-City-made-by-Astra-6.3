param([string]$Mode="test",[int]$Count=12)
$ErrorActionPreference="Stop"
$base=Split-Path -Parent $PSScriptRoot
$movie=Join-Path $base "outputs\Agra 02 - Through the Great Gate.mp4"
$still=Join-Path $base "outputs\Agra 02 - Through the Great Gate 4K.png"
$filter="format=gbrp16le,curves=master='0/0.008 0.16/0.139 0.47/0.467 0.75/0.779 1/1':b='0/0.011 0.28/0.288 0.55/0.55 1/0.988',vignette=angle=PI/8:eval=init:dither=0"
$finish="scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,unsharp=5:5:0.23:3:3:0.0"
$frames=Join-Path $PSScriptRoot "frames\film_%04d.png"
$audio=Join-Path $PSScriptRoot "GatewayMatch.wav"
if($Mode -eq 'still'){
    & ffmpeg -hide_banner -loglevel error -y -i (Join-Path $PSScriptRoot 'still.png') -filter_threads 4 -vf "$filter,format=rgb24" -frames:v 1 -update 1 $still
    exit $LASTEXITCODE
}
if($Mode -eq 'test'){$movie=Join-Path $PSScriptRoot 'tests\grade.mp4'}
if($Mode -eq 'film'){
    $Count=240
    for($n=1;$n -le $Count;$n++){
        $path=Join-Path $PSScriptRoot ('frames\film_{0:D4}.png' -f $n)
        if(!(Test-Path -LiteralPath $path) -or (Get-Item -LiteralPath $path).Length -lt 200000){throw "Incomplete frame $n"}
    }
}
$seconds=($Count/24).ToString('F6',[System.Globalization.CultureInfo]::InvariantCulture)
& ffmpeg -loglevel error -hide_banner -y -framerate 24 -start_number 1 -i $frames -i $audio -map 0:v:0 -map 1:a:0 -filter_threads 4 -vf "$filter,$finish" -t $seconds -c:v libx264 -preset slow -crf 13 -threads 6 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -ac 2 -metadata 'title=Through the Great Gate | Agra, c. 1653' -metadata 'comment=Agra, c. 1653. A cinematic reconstruction in Blender.' -movflags +faststart $movie
if($LASTEXITCODE -ne 0){throw "Encoding failed"}
if($Mode -eq 'test'){
    & ffmpeg -hide_banner -loglevel error -y -i $movie -frames:v 1 -update 1 (Join-Path $PSScriptRoot 'tests\grade.png')
}
& ffprobe -hide_banner -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate,channels:format=duration,size -of json $movie
