"""One-run AC queue. Run with --check for validation only. Does not alter power plans."""
from pathlib import Path
import os,sys,shutil,subprocess as sp,time,ctypes,msvcrt,wave,traceback,datetime
from PIL import Image
D=Path(__file__).resolve().parent
R=D.parent
O=R/'outputs'/'Living City'
O.mkdir(exist_ok=True,parents=True)
B=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
PY=Path(sys.executable).with_name('python.exe')
OLD=R/'outputs'/'Inside Agra'/'Agra 1653 - Inside the Taj Mahal.blend'
FINAL=O/'Agra 1653 - The Living City.blend'
jobs=[('Return','chamber/Hall.blend',841,912,[841,876,877,902]),('Terrace','short/Gate.blend',913,984,[913,959]),('Street','',985,1200,[985,1010,1087,1148,1180]),('City','work/expanded.blend',1201,1320,[1201,1319])]
def stamp():return datetime.datetime.now().isoformat(timespec='seconds')
def status(line):
    line=f'{stamp()}  {line}'
    (D/'status.txt').write_text(line+'\n',encoding='utf8')
    with (D/'queue.log').open('a',encoding='utf8') as f:print(line,file=f)
def ac():
    b=(ctypes.c_ubyte*12)()
    return ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(b)) and b[0]==1
def wait():
    if not ac():
        status('Waiting for AC power. Queue PID '+str(os.getpid()))
        while not ac():time.sleep(15)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
def run(name,cmd):
    wait()
    status(name)
    with (D/(name+'.log')).open('ab') as f:
        sp.run(list(map(str,cmd)),check=True,stdout=f,stderr=sp.STDOUT,cwd=R,creationflags=sp.CREATE_NO_WINDOW)
def blender(file,script,*args):
    return [B,'-b','--factory-startup','-noaudio',*([file] if file else []),'--python-exit-code','1','-P',D/script,'--',*args]
def validate():
    assert OLD.is_file() and OLD.with_suffix('.mp4').is_file() and PY.is_file() and B.is_file()
    assert shutil.which('ffmpeg') and shutil.which('ffprobe')
    for tag,src,*_ in jobs:assert not src or (R/src).is_file()
    for f,n in [('City.wav',20),('Full.wav',55)]:
        with wave.open(str(D/f)) as a:assert a.getnchannels()==2 and a.getframerate()==48000 and a.getnframes()==n*48000
    for name in ['shots','crowd','street','stalls','atmos','finish','package','review','compare','play']:
        p=D/(name+'.py');compile(p.read_text(encoding='utf-8-sig'),str(p),'exec')
    assert shutil.disk_usage(D).free>8e9
def check(i):
    with Image.open(D/'frames'/f'film_{i:04d}.png') as im:
        assert im.size==(1920,1080)
        lo,hi=im.convert('L').getextrema()
        assert hi-lo>36,i
def main():
    validate()
    if '--check' in sys.argv:
        print('All inputs available. AC connected:',ac());return
    wait()
    for tag,src,a,b,test in jobs:
        mark=time.time()
        run(tag+' proofs',blender(src,'shots.py',tag,'save',*test))
        for i in test:check(i)
        run(tag+' film',blender(D/(tag+'.blend'),'shots.py',tag,'loaded','full','stills'))
        for i in range(a,b+1):check(i)
        status(f'{tag} complete in {time.time()-mark:.0f} s including proofs and stills')
    run('Encoding',[PY,D/'finish.py'])
    run('Packaging',blender(OLD,'package.py'))
    run('Verification',blender(FINAL,'review.py'))
    run('Comparison',[PY,D/'compare.py'])
    wait()
    status('Opening film')
    plog=D/'play.log'
    plog.write_text('')
    proc=sp.Popen([str(B),'--factory-startup',str(FINAL),'-P',str(D/'play.py')],cwd=R)
    for tick in range(210):
        time.sleep(1)
        msg=plog.read_text(encoding='utf8',errors='ignore')
        if 'Playback finished' in msg:
            status('Completed. Film verified and played. '+str(FINAL));return
        if proc.poll() is not None or 'Playback stopped' in msg or 'Workspace changed' in msg:break
    status('Film verified. Playback ended early or could not be confirmed. '+str(FINAL))
if __name__=='__main__':
    if '--check' in sys.argv:main()
    else:
        lock=(D/'queue.lock').open('a+b')
        lock.seek(0)
        msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        try:main()
        except Exception:
            status('Stopped. '+traceback.format_exc())
            raise
        finally:ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
