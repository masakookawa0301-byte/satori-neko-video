"""Optional. Regenerate the bundled OFL glyphs for new lines using full Yuji fonts."""
from pathlib import Path
import sys
from fontTools import subset
from fontTools.ttLib import TTFont

root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent))
from titles import NAME,HEAD,TEXT

def main(src):
    chars=set(map(ord,HEAD+NAME+''.join(row[2] for row in TEXT.values())+'　'))
    for face in ('Boku','Syuku'):
        f=TTFont(src/f'Yuji{face}-Regular.ttf')
        missing=chars-set(f.getBestCmap())
        if missing:raise ValueError('収録されていない文字 '+''.join(map(chr,sorted(missing))))
        subsetter=subset.Subsetter()
        subsetter.populate(unicodes=chars)
        subsetter.subset(f)
        f.save(root/(face+'.ttf'))
if __name__=='__main__':main(Path(sys.argv[1]))
