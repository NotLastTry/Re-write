import os
import math
from PIL import Image, ImageDraw, ImageFont

base = r"C:\Addons\Work\Unity\Projects\Re-write\Docs\coursework"
charts = os.path.join(base, "charts")
os.makedirs(charts, exist_ok=True)

FONT = "C:/Windows/Fonts/arial.ttf"
BOLD = "C:/Windows/Fonts/arialbd.ttf"
W, H = 1200, 700
BG = (255, 255, 255)
AXIS = (60, 60, 60)
RED = (192, 80, 77)
BLUE = (79, 129, 189)


def draw_bars(path, title, groups, values_before, values_after, ylabel, log=False, fmt="{:.1f}"):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    title_font = ImageFont.truetype(BOLD, 32)
    label_font = ImageFont.truetype(FONT, 22)
    small = ImageFont.truetype(FONT, 18)

    d.text((W // 2, 30), title, font=title_font, fill=(30, 30, 30), anchor="ma")

    left, right, top, bottom = 110, W - 60, 110, H - 110
    d.line([(left, top), (left, bottom)], fill=AXIS, width=2)
    d.line([(left, bottom), (right, bottom)], fill=AXIS, width=2)

    max_value = max(max(values_before), max(values_after))
    if log:
        scale_max = math.log10(max_value * 1.2)
        def h(v):
            return (math.log10(max(v, 0.1)) / scale_max) * (bottom - top)
    else:
        scale_max = max_value * 1.15
        def h(v):
            return (v / scale_max) * (bottom - top)

    n = len(groups)
    slot = (right - left) / n
    bar_w = slot * 0.28
    for i, name in enumerate(groups):
        cx = left + slot * (i + 0.5)
        for j, (vals, color) in enumerate(((values_before, RED), (values_after, BLUE))):
            v = vals[i]
            bh = h(v)
            x0 = cx - bar_w + j * bar_w
            d.rectangle([x0, bottom - bh, x0 + bar_w - 4, bottom], fill=color)
            d.text((x0 + (bar_w - 4) / 2, bottom - bh - 26), fmt.format(v), font=small,
                   fill=(40, 40, 40), anchor="ma")
        d.text((cx, bottom + 14), name, font=label_font, fill=(30, 30, 30), anchor="ma")

    d.text((left - 20, top + (bottom - top) / 2), ylabel, font=label_font, fill=(30, 30, 30), anchor="mm")
    # legend
    d.rectangle([right - 240, top + 10, right - 210, top + 30], fill=RED)
    d.text((right - 200, top + 8), "До", font=label_font, fill=(30, 30, 30))
    d.rectangle([right - 130, top + 10, right - 100, top + 30], fill=BLUE)
    d.text((right - 90, top + 8), "После", font=label_font, fill=(30, 30, 30))

    img.save(path)


draw_bars(os.path.join(charts, "frame_time.png"),
          "Время кадра по фазам маршрута, мс",
          ["Простой", "Ходьба", "Обзор", "Правка"],
          [4.51, 3.79, 3.71, 23.22], [4.43, 3.68, 3.55, 3.53],
          "мс")

draw_bars(os.path.join(charts, "spikes.png"),
          "Пики: телепорт и правка блока, мс (лог. шкала)",
          ["Пик телепорта", "Правка блока"],
          [194.9, 23.22], [30.8, 3.53],
          "мс", log=True)

draw_bars(os.path.join(charts, "geometry.png"),
          "Геометрия: треугольники (тыс.) и подмеши",
          ["Треугольники, тыс.", "Подмеши"],
          [116.3, 413], [61.9, 220],
          "кол-во", fmt="{:.0f}")

print("charts done")
