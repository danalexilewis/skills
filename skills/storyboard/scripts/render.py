#!/usr/bin/env python3
"""Render captioned frames or action/result pairs from a JSON manifest."""
import argparse
import json
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

INK = "#172b39"
MUTED = "#435866"
ORANGE = "#bd4319"
GREEN = "#00775e"
PADDING = 28
GAP = 20
PANEL = (500, 340)


def label(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip() or len(value) > 240:
        raise ValueError(f"{key} must be a non-empty string of up to 240 characters")
    return value.strip()


def coordinates(value, keys):
    numbers = tuple(value[key] for key in keys)
    if any(type(n) not in (int, float) or not math.isfinite(n) for n in numbers):
        raise ValueError("annotation coordinates must be finite numbers")
    return numbers


def rectangle(value, image_size):
    x, y, width, height = coordinates(value, ("x", "y", "width", "height"))
    if min(x, y) < 0 or min(width, height) <= 0 or x + width > image_size[0] or y + height > image_size[1]:
        raise ValueError("box or crop lies outside its frame")
    return x, y, x + width, y + height


def render_frame(directory, frame, point, color):
    file = (directory / label(frame, "file")).resolve()
    if not file.is_relative_to(directory) or file.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
        raise ValueError("use a PNG or JPEG inside the manifest directory")
    with Image.open(file) as source:
        image = ImageOps.exif_transpose(source).convert("RGBA")
    bounds = (0, 0, *image.size)
    crop = rectangle(frame["crop"], image.size) if "crop" in frame else bounds
    box = rectangle(frame["box"], image.size) if "box" in frame else None
    hit = coordinates(point, ("x", "y")) if point is not None else None
    if box and (box[0] < crop[0] or box[1] < crop[1] or box[2] > crop[2] or box[3] > crop[3]):
        raise ValueError("annotation box must fit within its crop")
    if hit and not (crop[0] <= hit[0] < crop[2] and crop[1] <= hit[1] < crop[3]):
        raise ValueError("click point must fit within its crop")
    if hit and box and not (box[0] <= hit[0] <= box[2] and box[1] <= hit[1] <= box[3]):
        raise ValueError("click point must fit within its annotation box")

    panel = Image.new("RGB", PANEL, "#edf1f5")
    cropped = image.crop(tuple(round(edge) for edge in crop))
    thumbnail = ImageOps.contain(cropped, (PANEL[0] - 20, PANEL[1] - 20), Image.Resampling.LANCZOS)
    left = (PANEL[0] - thumbnail.width) // 2
    top = (PANEL[1] - thumbnail.height) // 2
    panel.paste(thumbnail, (left, top), thumbnail)
    draw = ImageDraw.Draw(panel)

    def project(x, y):
        return (left + (x - crop[0]) * thumbnail.width / (crop[2] - crop[0]),
                top + (y - crop[1]) * thumbnail.height / (crop[3] - crop[1]))

    if box:
        x1, y1 = project(*box[:2])
        x2, y2 = project(*box[2:])
        draw.rounded_rectangle((x1 - 2, y1 - 2, x2 + 2, y2 + 2), radius=5, outline=color, width=2)
    if hit:
        x, y = project(*hit)
        draw.ellipse((x - 12, y - 12, x + 12, y + 12), outline="white", width=5)
        draw.ellipse((x - 11, y - 11, x + 11, y + 11), outline=color, width=3)
    return panel


def wrap(draw, message, typeface, width):
    lines = []
    current = ""
    for char in message:
        if char == "\n" or draw.textlength(current + char, font=typeface) > width:
            head, space, tail = current.rpartition(" ")
            if char != "\n" and space:
                lines.append(head)
                current = tail + char
            else:
                lines.append(current.rstrip())
                current = "" if char == "\n" else char.lstrip()
        else:
            current += char
    return "\n".join([*lines, current.rstrip()])


def render(manifest, directory):
    steps = manifest.get("steps")
    if manifest.get("version") != 1 or not isinstance(steps, list) or not 1 <= len(steps) <= 24:
        raise ValueError("expected a version 1 manifest with 1–24 steps")
    columns = manifest.get("columns", 1 if len(steps) <= 3 else 2)
    if type(columns) is not int or not 1 <= columns <= 3:
        raise ValueError("columns must be 1, 2, or 3")
    title = label(manifest, "title")
    card_width = PANEL[0] * 2 + GAP + 2 * PADDING if any("before" in step for step in steps) else PANEL[0] + 2 * PADDING
    width = 2 * PADDING + columns * card_width + (columns - 1) * GAP
    title_font = ImageFont.load_default(size=34)
    caption_font = ImageFont.load_default(size=20)
    measure = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    heading = wrap(measure, title, title_font, width - 2 * PADDING)
    header = measure.multiline_textbbox((0, 0), heading, font=title_font)[3] + 2 * PADDING
    rows = []
    for row_start in range(0, len(steps), columns):
        cards = []
        for index, step in enumerate(steps[row_start:row_start + columns], start=row_start + 1):
            if "frame" in step:
                entries = [(f"{index:02d}  {label(step, 'caption')}", step["frame"], step.get("point"), INK)]
            else:
                entries = [(f"{index:02d}  {label(step, 'action')}", step["before"], step.get("point"), ORANGE),
                           (label(step, "consequence"), step["after"], None, GREEN)]
            cards.append([(wrap(measure, caption, caption_font, PANEL[0]), frame, point, color)
                          for caption, frame, point, color in entries])
        text_height = max(measure.multiline_textbbox((0, 0), caption, font=caption_font)[3]
                          for card in cards for caption, *_ in card)
        rows.append((cards, text_height, text_height + PANEL[1] + 3 * PADDING))

    canvas = Image.new("RGB", (width, header + sum(height + GAP for _, _, height in rows)), "#edf1f5")
    draw = ImageDraw.Draw(canvas)
    draw.multiline_text((PADDING, PADDING // 2), heading, font=title_font, fill=INK)
    y = header
    for cards, text_height, height in rows:
        for column, card in enumerate(cards):
            x = PADDING + column * (card_width + GAP)
            draw.rounded_rectangle((x, y, x + card_width, y + height), radius=16, fill="white", outline="#d4dfe6")
            for panel_index, (caption, frame, point, color) in enumerate(card):
                left = x + PADDING + panel_index * (PANEL[0] + GAP)
                draw.multiline_text((left, y + PADDING), caption, font=caption_font, fill=color if panel_index else MUTED)
                canvas.paste(render_frame(directory, frame, point, color), (left, y + 2 * PADDING + text_height))
        y += height + GAP
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        directory = args.manifest.resolve().parent
        output = args.output.resolve()
        frames = [step[key] for step in manifest["steps"] for key in ("frame", "before", "after") if key in step]
        if output == args.manifest.resolve() or any(output == (directory / frame["file"]).resolve() for frame in frames):
            raise ValueError("output must differ from the manifest and source frames")
        if output.suffix.lower() != ".png":
            raise ValueError("output filename must end in .png")
        image = render(manifest, directory)
        output.parent.mkdir(parents=True, exist_ok=True)
        image.save(output)
        print(output)
    except (AttributeError, KeyError, OSError, TypeError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
