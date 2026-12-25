"""python garden/fine_film.py --run renders a separate full film on AC.
Without --run only validate inputs and print the frame plan.
Use --name with a fresh name after editing either master to avoid stale frames.
"""
import argparse,subprocess
from pathlib import Path
import encode

D=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('--run',action='store_true')
p.add_argument('--name',default='Agra Fine')
a=p.parse_args()
if not a.name or a.name in ('.','..') or Path(a.name).name!=a.name:
    p.error('Use a single folder name')
out=encode.O/a.name
blender=Path(r'C:\Program Files\Blender Foundation\Blender 5.3\blender.exe')
assert blender.is_file() and (D/'Trilogy.wav').is_file()
jobs=[(D/'prelude'/'river.blend',-119,258,'river',['--river']),
      (D/'Garden master.blend',20,527,'garden',[])]
frames=[]
for project,start,end,part,extra in jobs:
    assert project.is_file()
    folder=out/part
    frames.extend(folder/f'film_{i:04d}.png' for i in (range(1,379) if part=='river' else range(20,528)))
    print(project.name,start,end,folder,flush=True)
    if a.run:
        subprocess.run([str(blender),'-b','--factory-startup','-noaudio',str(project),
            '--python-exit-code','1','-P',str(D/'render.py'),'--',str(start),str(end),
            '--ac','--fine','--destination',str(folder),*extra],check=True)
assert len(set(frames))==len(frames)==886
print(len(frames),'frames at 24 fps')
if a.run:
    encode.O=out
    encode.films['Trilogy']=('Agra - Fine',frames)
    encode.encode('Trilogy',workdir=out)
