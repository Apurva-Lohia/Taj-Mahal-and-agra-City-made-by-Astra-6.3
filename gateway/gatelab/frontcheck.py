from pathlib import Path
d=Path(__file__).resolve().parent.parent
__file__=str(d/'shoot.py')
src=(d/'shoot.py').read_text(encoding='utf8')
src=src[:src.index("for stage in [")]+"\nimport people\npeople.build_people()\nimport front\ncol=front.add_front()\nprint('COMPLETE',[(o.name,len(o.data.vertices)) for o in col.objects])\nprint('OLD',[(o.name,len(o.data.vertices)) for o in scene.objects if o.name.startswith('Takhtgah')])"
exec(compile(src,__file__,'exec'),globals())
