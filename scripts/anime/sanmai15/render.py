"""Trial 15. Build from the repository root. Exposures use the trial 14 clock."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path[1:1]=[str(here.parent/x) for x in ['sanmai14','sanmai13','sanmai12']]+[str(here.parent)]
import render12 as encoder
from motion import paper
import paws

def sequence(part):
    paper()
    with paws.cels():
        if part=='intro':
            import snow
            yield from snow.seq()
        elif part=='market':
            import wishes
            yield from wishes.seq()
        elif part=='head':
            yield from paws.comedy.run()
        elif part=='carve':
            yield from paws.carve.run()
        elif part=='grill':
            import roast
            from contour import collar
            with collar():yield from roast.cook()
        elif part=='ending':
            import wishes
            yield from wishes.ending()
        else:raise ValueError(part)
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
