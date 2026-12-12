"""Rebuild selected winter reels. Run from the repository root."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[1:1]=[str(here.parent/x) for x in ['sanmai13','sanmai12']]+[str(here.parent)]
import render12 as encoder
from motion import paper
def sequence(part):
    paper()
    if part=='head':
        import comedy
        yield from comedy.run()
    elif part=='carve':
        import carve
        yield from carve.run()
    elif part=='intro':
        import town, walk
        count=0
        for im,d in town.start():
            if count==78:
                steps=list(walk.walk())
                assert sum(d for _,d in steps)==48
                for p,f in steps:yield 'street',p,f
            if count<78 or count>=126:yield 'prayer' if count<78 else 'net',im,d
            count+=d
        assert count==181
    elif part=='market':
        import market
        yield from market.seq()
    elif part=='grill':
        import roast
        from contour import collar
        with collar():yield from roast.cook()
    elif part=='ending':
        import meal
        yield from meal.seq()

def cut(folder):
    import json,subprocess as sp
    a,b=[json.loads((folder/(p+'.json')).read_text()) for p in ['head','carve']]
    k=a.pop('end')
    a.update({name:f+k for name,f in b.items()})
    (folder/'cut.json').write_text(json.dumps(a))
    (folder/'cutlist').write_text('file head.mp4\nfile carve.mp4\n')
    sp.run('ffmpeg -v error -y -f concat -i cutlist -c copy cut.mp4'.split(),cwd=folder,check=True)
if __name__=='__main__':
    folder=Path(sys.argv[1]);folder.mkdir(exist_ok=True,parents=True)
    encoder.sequence=sequence
    for part in sys.argv[2:] or ['intro','market','head','carve','grill','ending','cut']:
        if part=='cut':cut(folder)
        else:encoder.run(folder,part)
