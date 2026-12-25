from pathlib import Path
d=Path(__file__).resolve().parent.parent
__file__=str(d/'shoot.py')
src=(d/'shoot.py').read_text(encoding='utf8')
src=src.replace("D/'tests'","D/'gatelab'")
src=src.replace("for stage in ['paving','fountains','orchard','life']:","for stage in ['paving']:")
src=src[:src.index("if (D/'people.py')")]+src[src.index('fog_all()\nscene.frame_set(1)'):]
import sys;sys.path.insert(0,str(d/'gatelab'))
src=src.replace('import gate','import gtest as gate')
exec(compile(src,__file__,'exec'),globals())

