"""Reuse the winter cels and common 24fps encoder; never change trial 12."""
import sys
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'sanmai12'))
import render12 as prev
import board13 as work
from motion import paper
base=prev.sequence

def sequence(part):
    if part=='cut':
        paper()
        yield from work.run()
    elif part=='market':
        import market
        paper()
        yield from market.seq()
    elif part=='ending':
        import meal
        paper()
        yield from meal.seq()
    elif part=='grill':
        import roast
        paper()
        yield from roast.cook()
    else:
        yield from base(part)

if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(exist_ok=True,parents=True)
    prev.sequence=sequence
    for part in sys.argv[2:] or ['intro','market','cut','grill','ending']:
        prev.run(folder,part)
