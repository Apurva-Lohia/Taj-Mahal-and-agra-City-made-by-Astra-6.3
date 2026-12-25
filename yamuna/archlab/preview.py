import pathlib
f=pathlib.Path(__file__).parent.parent/'shoot.py'
__file__=str(f)
src=f.read_text(encoding='utf8')
src=src[:src.index("load('water')")]+src[src.index("if (D/'mausoleum.py')"):]
src=src[:src.index("if (D/'boat.py')")]+src[src.index("fog_all()"):]
src=src.replace("D/'tests'","D/'archlab'")
exec(compile(src,str(f),'exec'),globals())
