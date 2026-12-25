from pathlib import Path
import cv2
D=Path(__file__).resolve().parent
m=D.parent/'outputs'/'Inside Agra'/'Agra 1653 - Inside the Taj Mahal.mp4'
c=cv2.VideoCapture(str(m))
for p in sorted((D/'preview').glob('*.png')):
    c.set(1,int(p.stem)-1)
    ok,f=c.read()
    assert ok
    e=cv2.absdiff(f,cv2.imread(str(p))).mean()
    print(p.name,round(e,3))
    assert e<5
assert len(list((D/'preview').glob('*.png')))==11
