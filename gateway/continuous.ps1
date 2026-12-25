$ErrorActionPreference="Stop"
$base=Split-Path -Parent $PSScriptRoot
$movie=Join-Path $base "outputs\Agra - From the Yamuna to the Great Gate.mp4"
$filter="format=gbrp16le,curves=master='0/0.008 0.16/0.139 0.47/0.467 0.75/0.779 1/1':b='0/0.011 0.28/0.288 0.55/0.55 1/0.988',vignette=angle=PI/8:eval=init:dither=0"
$finish="scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,unsharp=5:5:0.23:3:3:0.0"

$river=Join-Path $base "yamuna\frames\film_%04d.png"
$gate=Join-Path $PSScriptRoot "frames\film_%04d.png"
$audio=Join-Path $PSScriptRoot "soundlab\FirstCrossingToGate.wav"
# Count the common image once, and overlap exactly one frame of sound.
$fc="[0:v]trim=end_frame=240,setpts=PTS-STARTPTS[v0];[1:v]trim=end_frame=239,setpts=PTS-STARTPTS[v1];[v0][v1]concat=n=2:v=1:a=0,$filter,$finish[v];[2:a]asplit=2[before][after];[before]atrim=end_sample=480000,asetpts=PTS-STARTPTS[left];[after]atrim=start_sample=480000,asetpts=PTS-STARTPTS[right];[left][right]acrossfade=ns=2000:c1=tri:c2=tri[a]"
& ffmpeg -loglevel error -hide_banner -y -framerate 24 -start_number 1 -i $river -framerate 24 -start_number 2 -i $gate -i $audio -filter_complex_threads 4 -filter_complex $fc -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 13 -threads 6 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -ac 2 -metadata 'title=From the Yamuna to the Great Gate | Agra, c. 1653' -movflags +faststart $movie
if($LASTEXITCODE -ne 0){throw "Encoding the two-scene reel failed"}
& ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,duration,nb_frames,sample_rate,channels:format=duration,size -of json $movie
