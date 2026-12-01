#!/usr/bin/env python3
"""Отчёт по ЛР №3 (оптимизация графики).

Запуск:
    python build_report.py <каталог_lab3> <выходной_docx>
"""

import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

LOGO_WIDTH_CM = 2.6


def make_floating(drawing, pos_h_emu=-3810, pos_v_emu=104775):
    inline = drawing.find(qn("wp:inline"))
    if inline is None:
        return

    anchor = OxmlElement("wp:anchor")
    for key, value in (("distT", "0"), ("distB", "0"), ("distL", "114300"), ("distR", "114300"),
                       ("simplePos", "0"), ("relativeHeight", "251659264"), ("behindDoc", "0"),
                       ("locked", "0"), ("layoutInCell", "0"), ("allowOverlap", "1")):
        anchor.set(key, value)

    simple = OxmlElement("wp:simplePos"); simple.set("x", "0"); simple.set("y", "0")
    anchor.append(simple)

    pos_h = OxmlElement("wp:positionH"); pos_h.set("relativeFrom", "column")
    offset = OxmlElement("wp:posOffset"); offset.text = str(pos_h_emu); pos_h.append(offset)
    anchor.append(pos_h)

    pos_v = OxmlElement("wp:positionV"); pos_v.set("relativeFrom", "paragraph")
    offset_v = OxmlElement("wp:posOffset"); offset_v.text = str(pos_v_emu); pos_v.append(offset_v)
    anchor.append(pos_v)

    extent = inline.find(qn("wp:extent"))
    effect = inline.find(qn("wp:effectExtent"))
    doc_pr = inline.find(qn("wp:docPr"))
    frame_pr = inline.find(qn("wp:cNvGraphicFramePr"))
    graphic = inline.find(qn("a:graphic"))

    for child in (extent, effect):
        if child is not None:
            anchor.append(child)
    anchor.append(OxmlElement("wp:wrapNone"))
    for child in (doc_pr, frame_pr, graphic):
        if child is not None:
            anchor.append(child)

    drawing.remove(inline)
    drawing.append(anchor)


def style_document(document):
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(14)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.paragraph_format.line_spacing = 1.5
    style.paragraph_format.space_after = Pt(0)

    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)


def para(document, text="", bold=False, italic=False, size=14, font="Times New Roman",
         align=None, indent=None, space_before=0, space_after=0, line_spacing=1.5):
    item = document.add_paragraph()
    run = item.add_run(text)
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.name = font
    if align is not None:
        item.alignment = align
    if indent is not None:
        item.paragraph_format.first_line_indent = Cm(indent)
    item.paragraph_format.space_before = Pt(space_before)
    item.paragraph_format.space_after = Pt(space_after)
    item.paragraph_format.line_spacing = line_spacing
    return item


def mixed(document, parts):
    item = document.add_paragraph()
    item.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    item.paragraph_format.first_line_indent = Cm(1.25)
    item.paragraph_format.line_spacing = 1.5
    for text, bold in parts:
        run = item.add_run(text)
        run.bold = bold
        run.font.size = Pt(14)
        run.font.name = "Times New Roman"
    return item


def body(document, text):
    return para(document, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25)


def heading(document, text):
    return para(document, text, bold=True, space_before=10, space_after=2, line_spacing=1.15)


def bullet(document, text):
    item = document.add_paragraph()
    item.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    item.paragraph_format.left_indent = Cm(1.25)
    item.paragraph_format.line_spacing = 1.5
    run = item.add_run("• " + text)
    run.font.size = Pt(14)
    run.font.name = "Times New Roman"
    return item


def table(document, headers, rows):
    item = document.add_table(rows=1, cols=len(headers))
    item.style = "Table Grid"
    item.alignment = WD_TABLE_ALIGNMENT.CENTER

    for index, header in enumerate(headers):
        cell = item.rows[0].cells[index]
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        run = paragraph.add_run(header)
        run.bold = True
        run.font.size = Pt(10.5)
        run.font.name = "Times New Roman"

    for row in rows:
        cells = item.add_row().cells
        for index, value in enumerate(row):
            paragraph = cells[index].paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            run.font.size = Pt(10.5)
            run.font.name = "Times New Roman"

    document.add_paragraph()
    return item


def add_picture(document, path, width_cm=15.0):
    document.add_picture(path, width=Cm(width_cm))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.paragraphs[-1].paragraph_format.first_line_indent = Cm(0)


def caption(document, text):
    item = document.add_paragraph()
    item.alignment = WD_ALIGN_PARAGRAPH.CENTER
    item.paragraph_format.first_line_indent = Cm(0)
    item.paragraph_format.space_after = Pt(8)
    run = item.add_run(text)
    run.font.size = Pt(12)
    run.font.name = "Times New Roman"


def title_page(document, logo_path):
    spacing = 1.0
    para(document, "ФЕДЕРАЛЬНОЕ ГОСУДАРСТВЕННОЕ АВТОНОМНОЕ ОБРАЗОВАТЕЛЬНОЕ",
         bold=True, size=11, font="Arial", align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "УЧРЕЖДЕНИЕ ВЫСШЕГО ОБРАЗОВАНИЯ",
         bold=True, size=11, font="Arial", align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)

    logo_paragraph = document.add_paragraph()
    logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    logo_paragraph.paragraph_format.first_line_indent = Cm(0)
    logo_paragraph.paragraph_format.line_spacing = 1.0
    logo_paragraph.paragraph_format.space_after = Pt(0)
    logo_run = logo_paragraph.add_run()
    logo_run.add_picture(logo_path, width=Cm(LOGO_WIDTH_CM))
    make_floating(logo_paragraph._p.find(qn("w:r")).find(qn("w:drawing")))

    university = para(document, "МОСКОВСКИЙ ПОЛИТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ", bold=True, size=13,
                      font="Arial", align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    university.paragraph_format.left_indent = Cm(2.6)

    faculty = para(document, "Факультет Информационных технологий", bold=True, italic=True, size=11,
                   font="Arial", align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing, space_before=6)
    faculty.paragraph_format.left_indent = Cm(2.6)

    department = para(document, "Кафедра Информатики и информационных технологий", bold=True,
                      italic=True, size=11, font="Arial", align=WD_ALIGN_PARAGRAPH.CENTER,
                      line_spacing=spacing)
    department.paragraph_format.left_indent = Cm(2.6)

    document.add_paragraph()
    para(document, "направление подготовки", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "09.03.02 «Информационные системы и технологии»", bold=True, size=14,
         font="Arial", align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)

    document.add_paragraph()
    para(document, "ЛАБОРАТОРНАЯ РАБОТА № 3", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=spacing)
    document.add_paragraph()
    para(document, "Дисциплина: Методы оптимизации игровых проектов", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "Тема: Оптимизация графики в игровых проектах",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)

    document.add_paragraph()
    para(document, "Выполнил(а): студент(ка) группы ____231-339______",
         bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Нагорнов А.В.", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "(Фамилия И.О.)", size=8, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Дата, подпись ______01.12.26______  ___________",
         bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "(Дата)                                (Подпись)", size=8,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)

    document.add_paragraph()
    para(document, "Проверил: _______________________  ___________",
         bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "(Фамилия И.О., степень, звание)          (Оценка)", size=8,
         align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "Дата, подпись ________________  ___________",
         bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "(Дата)                                (Подпись)", size=8,
         align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)

    document.add_paragraph()
    para(document, "Замечания: _______________________________________________________",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "__________________________________________________________________",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)

    for _ in range(2):
        document.add_paragraph()

    para(document, "Москва", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)


def build(lab_dir, output_path):
    document = Document()
    style_document(document)
    title_page(document, os.path.join(lab_dir, "assets", "logo.png"))
    document.add_page_break()

    mixed(document, [
        ("Цель: ", True),
        ("изучить основные подходы к оптимизации графики в игровых приложениях, на практике "
         "использовать LOD, batching и occlusion culling, а также проанализировать влияние различных "
         "методов освещения на производительность и качество изображения.", False),
    ])
    mixed(document, [
        ("Задание: ", True),
        ("реализовать LOD для моделей сцены, сравнить методы освещения (реальное время, тени, "
         "запечённое освещение), включить batching и occlusion culling, снять замеры производительности "
         "и оформить отчёт с таблицами и выводами.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    # ---------------------------------------------------------------- 2
    heading(document, "2. LOD (уровни детализации)")
    body(document, "Для сцены собрана колонна с тремя уровнями детализации: L0 — 64 сегмента по "
                   "окружности и 24 кольца (3072 треугольника), L1 — 16 на 8 (256 треугольников), "
                   "L2 — 6 на 3 (36 треугольников). Уровни объединены в LOD Group с порогами 55 %, "
                   "22 % и 5 % высоты экрана: вблизи показывается L0, на средней дистанции — L1, "
                   "вдали — L2, за порогом 5 % колонна отсекается. Сцена содержит 132 колонны "
                   "(76 статических и 56 динамических), стену-окклюдер и землю.")
    body(document, "Замеры: без LOD все колонны рисуются уровнем L0 — 242 FPS и 4.13 мс на кадр "
                   "(p95 4.71 мс), GPU 3.99 мс; с включённым LOD — 272 FPS и 3.68 мс (p95 4.32 мс), "
                   "GPU 3.35 мс. Кадр ускоряется примерно на 11 %, хотя треугольников становится "
                   "в девять раз меньше (около 405 тысяч против 45 тысяч): сцена ограничена не "
                   "геометрией, а освещением и работой главного потока.")
    body(document, "Визуально переключение незаметно: на дальних дистанциях силуэт колонны при L1 и L2 "
                   "не отличается от L0, а вблизи всегда показывается полный уровень детализации.")

    # ---------------------------------------------------------------- 3
    heading(document, "3. Сравнение методов освещения")
    body(document, "В сцене четыре точечных источника (тени Soft, радиус 30 м) и направленный свет. "
                   "Для сравнения подготовлены два набора источников: реального времени и запечённый "
                   "(Baked). Свет и occlusion culling запечены в редакторе: две lightmap-карты и карта "
                   "occlusion culling. Во время теста конфигурации включались по очереди, параметры "
                   "сцены и камеры не менялись, каждый замер длился три секунды после секунды прогрева.")
    table(document,
          ["Конфигурация", "FPS", "Кадр, мс", "p95, мс", "GPU, мс"],
          [
              ["Реальное время, тени включены", "271.8", "3.68", "4.32", "3.35"],
              ["Реальное время, тени выключены", "391.7", "2.55", "3.00", "2.44"],
              ["Два точечных источника", "294.8", "3.39", "3.86", "3.32"],
              ["Только ambient", "435.3", "2.30", "2.79", "2.16"],
              ["Запечённое освещение", "433.5", "2.31", "2.79", "2.24"],
          ])
    body(document, "Тени — самая дорогая часть освещения: их отключение сокращает кадр на 31 % "
                   "(3.68 → 2.55 мс), а GPU-время — на 27 %. Каждый точечный источник стоит около "
                   "0.1 мс: переход с четырёх на два источника даёт 3.68 → 3.39 мс. Запечённое "
                   "освещение по стоимости почти совпадает с полным отключением света (2.31 против "
                   "2.30 мс), но сохраняет мягкие тени и заполняющий свет — для статической геометрии "
                   "это лучший баланс качества и производительности.")

    # ---------------------------------------------------------------- 4
    heading(document, "4. Batching и occlusion culling")
    body(document, "Статическая часть сцены (76 колонн, стена и земля) помечена флагами Static "
                   "Batching и Occluder/Occludee Static: статический батчинг объединяет их в общие "
                   "меши, а по стене запекается карта occlusion culling. Динамические колонны "
                   "(56 штук) используют GPU instancing — материал с включённым instancing рисует "
                   "одинаковые меши одним вызовом.")
    body(document, "Отключение instancing: 271.2 FPS и 3.69 мс против 271.8 FPS и 3.68 мс — разница "
                   "в пределах погрешности, потому что статическая группа уже объединена статическим "
                   "батчингом, а динамических колонн немного. Отключение occlusion culling: 271.7 FPS "
                   "и 3.68 мс — эффекта нет: за стеной находится только задняя группа из 28 колонн, "
                   "и её вклад теряется на фоне стоимости теней. В больших сценах с плотной застройкой "
                   "occlusion culling и batching дают заметно больше.")
    body(document, "Счётчики draw calls (ProfilerRecorder) в standalone-билде оказались недоступны — "
                   "профайлер в билде не собирает счётчики рендера без подключённого Profiler, поэтому "
                   "оценка батчей сделана по структуре сцены: статическая группа сливается в один батч "
                   "на материал, динамическая при включённом instancing — в один вызов на меш.")

    # ---------------------------------------------------------------- 5
    heading(document, "5. Результаты и визуальное качество")
    table(document,
          ["Конфигурация", "FPS", "Кадр, мс", "p95, мс", "GPU, мс"],
          [
              ["Базовый (LOD, instancing, occlusion, тени)", "271.8", "3.68", "4.32", "3.35"],
              ["LOD выключен", "242.3", "4.13", "4.71", "3.99"],
              ["Instancing выключен", "271.2", "3.69", "4.27", "3.46"],
              ["Occlusion culling выключен", "271.7", "3.68", "4.38", "3.40"],
              ["Тени выключены", "391.7", "2.55", "3.00", "2.44"],
              ["Два источника света", "294.8", "3.39", "3.86", "3.32"],
              ["Только ambient", "435.3", "2.30", "2.79", "2.16"],
              ["Запечённое освещение", "433.5", "2.31", "2.79", "2.24"],
          ])
    body(document, "Разброс между запусками составляет около 5 %, поэтому выводы делались по разнице "
                   "больше 8 %: это касается LOD, числа источников и теней. Разница в instancing "
                   "и occlusion culling меньше погрешности и в этой сцене не значима.")

    add_picture(document, os.path.join(lab_dir, "captures", "baseline.png"), 15.0)
    caption(document, "Рис. 1. Базовый вариант: реальное время, четыре точечных источника, мягкие тени")

    add_picture(document, os.path.join(lab_dir, "captures", "baked.png"), 15.0)
    caption(document, "Рис. 2. Запечённое освещение: мягкие тени в lightmap, стоимость как у ambient")

    add_picture(document, os.path.join(lab_dir, "captures", "shadows_off.png"), 15.0)
    caption(document, "Рис. 3. Те же источники без теней: кадр на 31 % быстрее, но сцена «плоская»")

    add_picture(document, os.path.join(lab_dir, "captures", "ambient_only.png"), 15.0)
    caption(document, "Рис. 4. Только ambient: минимальная стоимость, полностью теряются объём и тени")

    heading(document, "Вывод")
    body(document, "Для этой сцены самые эффективные приёмы — управление тенями и переход на запечённое "
                   "освещение: отключение теней ускоряет кадр на 31 %, а baked-освещение даёт почти "
                   "стоимость ambient при сохранении мягких теней и заполняющего света. LOD уменьшает "
                   "число треугольников в девять раз и ускоряет кадр на 11 % — геометрия здесь не была "
                   "узким местом, но на больших сценах выигрыш будет расти. Batching и occlusion culling "
                   "в этом масштабе не дали измеримого эффекта: статическая геометрия уже объединена, "
                   "а за стеной скрыто мало объектов; их стоит включать в плотных сценах с большим "
                   "числом объектов. По качеству изображения компромисс очевиден: реальное время с тенями "
                   "даёт самую контрастную картинку, baked — мягкую и стабильную, ambient — самую дешёвую, "
                   "но плоскую.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
