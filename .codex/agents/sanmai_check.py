"""第4話の秒数表と採用素材を読む。画像処理・書き込み・通信は行わない。"""

import argparse
import csv
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORK = ROOT / "anime_work/04_sanmai"
SHEET = ROOT / "台本/04_三枚おろし_秒数表.csv"
FPS = 24


def check_cut(src, hold, mode, frames):
    folder = WORK / src
    files = sorted(p.name for p in folder.glob("[0-9][0-9]*.png") if p.is_file())
    if not files:
        yield "連番なし（取得範囲も確認）"
        return
    if "_ib" in src:
        yield "旧中割り素材を確認"
    if files != [f"{i:02}.png" for i in range(1, len(files) + 1)]:
        yield "連番の欠番または別案の混入"
    if not re.fullmatch(r"[1-9]\d*(\|[1-9]\d*)*", hold):
        yield "保持数の書式を確認"
        return
    holds = list(map(int, hold.split("|")))
    if len(holds) > 1:
        if len(holds) != len(files) or sum(holds) != frames:
            yield f"原画{len(files)}枚に保持{len(holds)}件・計{sum(holds)}f"
    elif mode == "once" and (len(files) - 1) * holds[0] >= frames:
        yield "末尾に表示されない原画あり"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sheet", nargs="?", type=Path, default=SHEET)
    sheet = parser.parse_args().sheet
    total = count = 0
    with sheet.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.reader(stream)
        next(rows)
        for row in rows:
            if not row or not row[0]:
                continue
            count += 1
            frames = round(float(row[0]) * FPS)
            src = row[1]
            if re.fullmatch(r"cut[0-9a-zA-Z_]+", src):
                notes = list(check_cut(src, row[2], row[3], frames))
            elif re.fullmatch(r"panel\d+", src):
                notes = ["本人イメージの仮素材・完成前に差し替え確認"]
            else:
                notes = ["参照先を手動確認"]
            print(f"{total/FPS:5.2f}〜{(total+frames)/FPS:5.2f}秒  "
                  f"{src:14} {frames:3}f  {' / '.join(notes)}".rstrip())
            total += frames
    print(f"{count}行  {FPS}fps  {total}フレーム  {total/FPS:.2f}秒（表から算出）")


if __name__ == "__main__":
    main()
