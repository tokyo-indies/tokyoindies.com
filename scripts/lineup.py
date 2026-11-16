#!/usr/bin/env python
# generate social media posts
import sys
import re

import argparse


from util import read_tsv, fetch_image

from PIL import Image, ImageOps


def build_image(
    presentations,
    default="tokyo-indies-3.2.png",
    rows=2,
    cols=2,
    ww=960,
    hh=540,
    border=10,
):
    # build a composite image with the lineup

    # the final image is 1080x1080 px with 10px borders
    # so each cell is 525x346

    fw = (ww * cols) + (border * (cols + 1))
    fh = (hh * rows) + (border * (rows + 1))
    sz = (ww, hh)

    images = [fetch_image(pres["image"]) for pres in presentations]
    default = Image.open(default)
    while len(images) < (rows * cols):
        images.append(default)
    images = [ImageOps.fit(ii, sz) for ii in images]

    margin = 10
    x = margin
    y = margin
    canvas = Image.new(mode="RGB", size=(fw, fh), color="white")

    for ii, image in enumerate(images):
        row = ii // cols
        col = ii % cols

        offset = (
            (margin + (col * margin) + (col * sz[0])),
            (margin + (row * margin) + (row * sz[1])),
        )
        canvas.paste(image, offset)

    return canvas


def post_twitter(intro, presentations):
    out = intro + "\n\n"
    for presen in presentations:
        title = presen["title"]
        handle = presen["twitter"]
        if not handle:
            handle = "/ " + presen["name"]
        out += f"- {title} {handle}\n"

    return out


def post_bluesky(intro, presentations):
    out = intro + "\n\n"

    for presen in presentations:
        title = presen["title"]
        if link := presen["homepage"]:
            title = f"[{title}]({link})"
        handle = presen.get("bluesky")
        if not handle:
            handle = "/ " + presen["name"]

        out += f"- {title} {handle}\n"

    return out


def post_discord(intro, presentations):
    out = intro + "\n\n"

    for presen in presentations:
        title = presen["title"]
        handle = presen["discord"] or presen["name"]
        if link := presen["homepage"]:
            title = f"[{title}]({link})"
        if pv := presen["pv"]:
            handle += f" [(PV)]({pv})"
        out += f"- {title} {handle}\n"

    return out


def post_markdown(intro, presentations):
    out = intro + "\n\n"

    for presen in presentations:
        title = presen["title"]
        handle = presen["name"]
        if link := presen["homepage"]:
            title = f"[{title}]({link})"
        if pv := presen["pv"]:
            handle += f" [(PV)]({pv})"
        out += f"- {title} {handle}\n"

    return out


def main():
    parser = argparse.ArgumentParser(
        prog="lineup.py", description="Generate lineup text and image"
    )
    parser.add_argument("presentations", help="presentations TSV file")
    parser.add_argument("-r", "--rows", default=3, help="grid rows")
    parser.add_argument("-c", "--cols", default=2, help="grid columns")
    # this image can be changed for seasonal specials
    parser.add_argument(
        "-i", "--image", default="tokyo-indies-3.2.png", help="default grid image"
    )
    args = parser.parse_args()

    intro = "今月の紹介作品:"

    # 0. read in tsv
    with open(args.presentations) as tsvfile:
        presentations = read_tsv(tsvfile)

    # 1. twitter
    print("----- twitter -----")
    print(post_twitter(intro, presentations))

    # 2. bluesky
    print()
    print("----- bluesky -----")
    print(post_bluesky(intro, presentations))

    # 3. discord
    print()
    print("----- discord -----")

    print(post_discord(intro, presentations))

    print()
    print("----- markdown -----")
    print(post_markdown(intro, presentations))

    # other parameters can be added if actually needed
    image = build_image(
        presentations, default=args.image, rows=args.rows, cols=args.cols
    )

    image.save("lineup.png")
    print("Wrote lineup image to lineup.png")


if __name__ == "__main__":
    main()
