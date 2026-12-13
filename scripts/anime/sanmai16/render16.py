"""Render the winter short with its captions on the original 24 fps exposure sheet."""
import sys,json
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[1:1]=[str(here.parent/x) for x in ('sanmai15','sanmai14','sanmai13','sanmai12')]+[str(here.parent)]
import render12 as encoder
import render as previous
import paws,fillet
from motion import paper
import titles

PARTS=['intro','market','head','carve','grill','ending']

def action(part):
    if part in ('intro','market','carve'):
        paper()
        with paws.cels():
            if part=='carve':yield from fillet.sequence()
            else:
                import story
                yield from (story.intro() if part=='intro' else story.market())
    else:yield from previous.sequence(part)

def sequence(part):
    pos=0
    marks={}
    for name,im,d in action(part):
        start=marks.setdefault(name,pos)
        yield name,titles.ink(im,name,pos-start),d
        pos+=d
    titles.validate(marks,pos)

if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True)
    encoder.sequence=sequence
    for part in sys.argv[2:] or PARTS:
        assert part in PARTS
        encoder.run(folder,part)
