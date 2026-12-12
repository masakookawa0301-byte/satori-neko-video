"""24fps. 露出表は絵と音で共用。リポジトリ直下から実行。"""
from pathlib import Path
import sys, subprocess as sp, json
import town, kitchen
def sequence(part):
    kitchen.paper()
    if part=='intro':
        for im,d in town.start():yield 'opening',im,d
        return
    if part=='market':
        for n in range(4):
            for im,d in town.collect(n):yield 'jar'+str(n),im,d
        for i in range(15):
            yield 'wicker',kitchen.wicker(i),2 if 7<=i<=12 else 3
        for im,d in town.tie():yield 'tie',im,d
        for im,d in town.sharpen():yield 'stone',im,d
    elif part=='cut':
        for name,t,im,d in kitchen.cutseq():yield name,im,d
    elif part=='grill':
        import fire
        yield from fire.cook()
    elif part=='ending':
        import ending
        yield from ending.seq()

def run(folder,part):
    marks={}
    out=folder/part
    f=sp.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s 1280x720 -r 24 -i - -an -vf scale=out_color_matrix=bt709,format=yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 15 -tune animation -preset veryfast -threads 2 -g 48'.split()+[str(out)+'.mp4'],stdin=sp.PIPE)
    count=0
    for name,im,d in sequence(part):
        if name not in marks:
            marks[name]=count
            print(name,count,flush=True)
        assert im.size==(1280,720) and im.mode=='RGB'
        data=im.tobytes()
        for _ in range(d): f.stdin.write(data)
        count+=d
    f.stdin.close()
    assert f.wait()==0
    marks['end']=count
    out.with_suffix('.json').write_text(json.dumps(marks))
if __name__=='__main__':
    folder=Path(sys.argv[1])
    folder.mkdir(parents=True,exist_ok=True)
    for part in sys.argv[2:] or ['intro','market','cut','grill','ending']: run(folder,part)
