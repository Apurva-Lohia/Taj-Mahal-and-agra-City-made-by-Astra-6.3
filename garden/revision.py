"""Run python garden/revision.py edited.blend 391 414 --run for a local edit.
Choose the entire affected range, including motion blur and lighting changes.
Without --run this only checks the plan. Uses original audio and timing."""
from pathlib import Path
import argparse, subprocess, tempfile
import encode
D=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('blend',type=Path)
p.add_argument('first',type=int)
p.add_argument('last',type=int)
p.add_argument('--run',action='store_true')
p.add_argument('--fine',action='store_true',help='Use faster mist sampling and higher sample counts')
args=p.parse_args()
project=args.blend.resolve(strict=True)
if not 20<=args.first<=args.last<=527: p.error('Select Garden master frames 20 through 527')
title,frames=encode.films['Trilogy']
changes={D/'frames'/f'film_{i:04d}.png' for i in range(args.first,args.last+1)}
assert changes.issubset(frames)
for f in set(frames)-changes:
    with f.open('rb') as stream:
        stream.seek(-8,2)
        if stream.read(4)!=b'IEND': raise ValueError(f)
print(f'Reuse {len(frames)-len(changes)} original PNGs. Render {len(changes)} frames.',flush=True)
if args.run:
    out=Path(tempfile.mkdtemp(prefix='Agra-edit-',dir=encode.O))
    print(out,flush=True)
    subprocess.run([r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe','-b','--factory-startup','-noaudio',str(project),'--python-exit-code','1','-P',str(D/'render.py'),'--',str(args.first),str(args.last),'--ac','--destination',str(out),*(['--fine'] if args.fine else [])],check=True)
    encode.O=out
    encode.films['Trilogy']=(title,[out/f.name if f in changes else f for f in frames])
    encode.encode('Trilogy',workdir=out)
