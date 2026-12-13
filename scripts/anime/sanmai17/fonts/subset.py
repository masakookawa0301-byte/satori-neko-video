"""Optional. Usage: python3 subset.py PATH/TO/YujiSyuku-Regular.ttf"""
from pathlib import Path
import sys
from fontTools import subset
from fontTools.ttLib import TTFont
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent))
from render17 import titles,configure
configure()
font=TTFont(sys.argv[1])
codes=set(map(ord,titles.NAME+titles.HEAD+''.join(v[2] for v in titles.TEXT.values())+'　'))
missing=codes-set(font.getBestCmap())
if missing:raise ValueError('未収録の文字 '+''.join(map(chr,sorted(missing))))
s=subset.Subsetter()
s.populate(unicodes=codes)
s.subset(font)
font.save(here/'Syuku.ttf')
