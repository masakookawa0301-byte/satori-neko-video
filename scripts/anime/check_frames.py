"""Codexが描いた連番原画（01.png, 02.png…）を自動で点検する。

使い方:
  python3 scripts/anime/check_frames.py FOLDER [--move "x1,y1,x2,y2"] [--hold 3]

  --move : 動いてよい範囲（画面を0〜1とした枠）。この外が前のコマから変わっていたら「背景ずれ」
  --hold : 試写GIFで1枚を何コマ（24fps）見せるか。既定3（3コマ打ち）

出力:
  FOLDER/contact.png  … 全コマの一覧（番号付き）
  FOLDER/preview.gif  … 3コマ打ちの試写
  画面に、コマごとの判定（OK / 要確認）を表示する。

判定は目安。最後は目で見て決める（docs/04_三枚おろし_制作計画.md の「判定基準」）。
"""

import argparse
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

SIZE = (1536, 1024)
OUTSIDE_DIFF = 6.0   # 動く範囲の外：平均の色差（0〜255）がこれ以上で背景ずれ
BBOX_JUMP = 0.06     # 墨の線の外接枠が画面の6%以上動いたら飛びすぎ
BRIGHT_JUMP = 8.0    # 全体の明るさの差
INK = 110            # これより暗い画素を墨の線とみなす


def load(path):
    im = Image.open(path).convert("RGB")
    return im, np.asarray(im.resize((384, 256), Image.LANCZOS)).astype(np.float32)


def ink_bbox(a):
    ys, xs = np.where(a.mean(axis=2) < INK)
    if len(xs) == 0:
        return None
    h, w = a.shape[:2]
    return np.array([xs.min() / w, ys.min() / h, xs.max() / w, ys.max() / h])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("folder")
    p.add_argument("--move", default="0,0,1,1")
    p.add_argument("--hold", type=int, default=3)
    args = p.parse_args()

    files = sorted(f for f in glob.glob(os.path.join(args.folder, "[0-9][0-9].png")))
    if not files:
        sys.exit(f"連番の画像（01.png…）が見つかりません: {args.folder}")
    x1, y1, x2, y2 = [float(v) for v in args.move.split(",")]

    prev = None
    problems = 0
    thumbs = []
    for f in files:
        im, a = load(f)
        notes = []
        if im.size != SIZE:
            notes.append(f"サイズ {im.size[0]}×{im.size[1]}（1536×1024ではない）")
        if prev is not None:
            h, w = a.shape[:2]
            mask = np.ones((h, w), bool)
            mask[int(y1 * h):int(y2 * h), int(x1 * w):int(x2 * w)] = False
            if mask.any():
                d = np.abs(a - prev)[mask].mean()
                if d >= OUTSIDE_DIFF:
                    notes.append(f"動く範囲の外が変わっている（差 {d:.1f}）")
            b0, b1 = ink_bbox(prev), ink_bbox(a)
            if b0 is not None and b1 is not None:
                jump = np.abs(b1 - b0).max()
                if jump >= BBOX_JUMP:
                    notes.append(f"線の外枠が {jump * 100:.0f}% 動いた（飛びすぎ？）")
            bj = abs(a.mean() - prev.mean())
            if bj >= BRIGHT_JUMP:
                notes.append(f"明るさが {bj:.1f} 変わった")
        status = "要確認" if notes else "OK"
        problems += bool(notes)
        print(f"{os.path.basename(f)}  {status}  {' / '.join(notes)}")
        prev = a
        thumbs.append(im.resize((480, 320), Image.LANCZOS))

    cols = min(4, len(thumbs))
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * 490 + 10, rows * 350 + 10), (250, 248, 240))
    dr = ImageDraw.Draw(sheet)
    for i, t in enumerate(thumbs):
        x, y = 10 + (i % cols) * 490, 10 + (i // cols) * 350
        sheet.paste(t, (x, y))
        dr.text((x + 6, y + 324), os.path.basename(files[i]), fill=(60, 40, 30))
    sheet.save(os.path.join(args.folder, "contact.png"))

    gif = [t.resize((384, 256)) for t in thumbs]
    gif[0].save(os.path.join(args.folder, "preview.gif"), save_all=True, append_images=gif[1:],
                duration=int(1000 * args.hold / 24), loop=0)
    print(f"\n{len(files)}枚中 要確認 {problems}枚 → contact.png / preview.gif を目で確認")


if __name__ == "__main__":
    main()
