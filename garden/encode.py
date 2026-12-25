from pathlib import Path
import sys,subprocess as sp, json,wave
D=Path(__file__).resolve().parent
R=D.parent;O=R/'outputs'
def seq(path,i,j):
    return [path/('film_%04d.png'%k) for k in range(i,j+1)]
river=seq(D/'prelude',1,120)+seq(R/'yamuna'/'frames',1,240)
gate=river[-1:]+seq(R/'gateway'/'bridge',241,258)+seq(D/'frames',20,240)
garden=seq(D/'frames',240,527)
films={
    'River':('Agra 01 - First Crossing extended',river),
    'Gate':('Agra 02 - Great Gate smooth',gate),
    'Garden':('Agra 03 - Garden of Paradise',garden),
    'Trilogy':('Agra - The Garden of Paradise',river+gate[1:]+garden[1:])}
assert [len(f[1]) for f in films.values()]==[360,240,288,886]
grade="format=gbrp16le,curves=master='0/0.008 0.16/0.139 0.47/0.467 0.75/0.779 1/1':b='0/0.011 0.28/0.288 0.55/0.55 1/0.988',vignette=angle=PI/8:eval=init:dither=0"
finish=grade+",scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd,format=yuv420p,unsharp=5:5:0.2:3:3:0"
def encode(tag,workdir=None):
    if tag=='still':
        sp.run(['ffmpeg','-loglevel','error','-y','-i',str(D/'still.png'),'-vf',grade+',format=rgb24','-frames:v','1','-update','1',str(O/'Agra 03 - Garden of Paradise 4K.png')],check=True)
        return
    title,files=films[tag]
    sound=D/(tag+'.wav')
    with wave.open(str(sound),'rb') as wav:
        assert wav.getframerate()==48000 and wav.getnframes()==len(files)*2000
    for path in files:
        assert path.is_file() and path.stat().st_size>200000,path
    dest=O/(title+'.mp4')
    temp=(workdir or D)/(tag+'.mp4')
    cmd=['ffmpeg','-loglevel','error','-y','-f','image2pipe','-framerate','24','-vcodec','png','-i','pipe:0','-i',str(sound),'-filter_threads','4','-vf',finish,'-c:v','libx264','-crf','13','-preset','medium','-threads','6','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-movflags','+faststart','-metadata','title='+title,str(temp)]
    if tag in ('Trilogy','Gate'):cmd[cmd.index('medium')]='veryfast'
    p=sp.Popen(cmd,stdin=sp.PIPE)
    for n,path in enumerate(files):
        p.stdin.write(path.read_bytes())
        if n%96==0:print(tag,n,len(files),flush=True)
    p.stdin.close();assert p.wait()==0
    tracks=json.loads(sp.check_output(['ffprobe','-v','error','-of','json','-show_streams',str(temp)]))['streams']
    pic,audio=tracks
    assert int(pic['nb_frames'])==len(files) and pic['width']==1920 and pic['height']==1080 and pic['r_frame_rate']=='24/1'
    assert abs(float(audio['duration'])-len(files)/24)<.002 and audio['channels']==2
    temp.replace(dest)
    print(dest,len(files),audio['duration'],flush=True)
if __name__=='__main__':
    for arg in sys.argv[1:]:encode(arg)
