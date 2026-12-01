#!/usr/bin/env python3
"""Отчёт по ЛР №3 (оптимизация графики) — замеры в реальной сцене TestScene.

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


def code(document, text):
    for line in text.split("\n"):
        item = document.add_paragraph()
        item.paragraph_format.line_spacing = 1.0
        item.paragraph_format.space_after = Pt(0)
        item.paragraph_format.left_indent = Cm(0.5)
        run = item.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(9)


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
        run.font.size = Pt(9.5)
        run.font.name = "Times New Roman"

    for row in rows:
        cells = item.add_row().cells
        for index, value in enumerate(row):
            paragraph = cells[index].paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            run.font.size = Pt(9.5)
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
        ("реализовать LOD для моделей сцены TestScene, сравнить методы освещения, включить batching "
         "и occlusion culling, снять замеры производительности и оформить отчёт с таблицами и выводами.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    # ---------------------------------------------------------------- 2
    heading(document, "2. LOD в воксельном мире TestScene")
    body(document, "Замеры проводятся в реальной сцене TestScene: процедурный воксельный мир, 13 колонн "
                   "по 4 чанка (52 чанка), чанк 32×32×32 блока, у каждого чанка 12 подмешей по материалам "
                   "блоков. LOD реализован на уровне чанка: для дальних чанков меш строится заново из тех "
                   "же вокселей с шагом 2 или 4 блока (крупные грани вместо мелких), кэшируется и "
                   "подменяет полный меш; у дальних чанков отключается MeshCollider. Контроллер "
                   "Lab3LodController раз в 0.25 с считает расстояние до камеры и выбирает уровень.")
    code(document, "public void ApplyLod(World world, int stride)\n"
                   "{\n"
                   "    if (stride == _lodStride) return;            // уже выбран этот уровень\n"
                   "    _lodStride = stride;\n"
                   "    _meshFilter.sharedMesh = stride == 1 ? _mesh : GetOrBuildLod(world, stride);\n"
                   "    if (_meshCollider != null) _meshCollider.enabled = stride == 1;\n"
                   "}\n"
                   "\n"
                   "// в контроллере: ближе одного чанка — полный меш, дальше — шаг 2, дальше 3 — шаг 4\n"
                   "int stride = 1;\n"
                   "if (distance > 1) stride = 2;\n"
                   "if (distance > 3) stride = 4;\n"
                   "chunk.ApplyLod(world, stride);")
    body(document, "Замер: без LOD — 366.9 FPS и 2.73 мс на кадр (p95 3.12 мс), GPU 2.69 мс, "
                   "101 636 треугольников; с LOD — 373.3 FPS и 2.68 мс (p95 3.08 мс), GPU 2.66 мс, "
                   "47 598 треугольников. Геометрии становится вдвое меньше, а кадр ускоряется только "
                   "на 2 %: сцена упирается в тени и освещение, а не в треугольники. Визуально дальние "
                   "чанки становятся грубее (крупные блоки), ближние не меняются.")

    # ---------------------------------------------------------------- 3
    heading(document, "3. Сравнение методов освещения")
    body(document, "В TestScene один направленный источник (реальное время, мягкие тени) и вершинное "
                   "затенение (AO) в шейдере блоков. Запечь свет для процедурных чанков нельзя: геометрия "
                   "создаётся в рантайме и не помечена статической, поэтому сравнение идёт между "
                   "режимами реального времени — с тенями, без теней, с дополнительными источниками "
                   "и с полностью выключенным светом.")
    table(document,
          ["Конфигурация", "FPS", "Кадр, мс", "p95, мс", "GPU, мс"],
          [
              ["Направленный свет, тени включены", "366.9", "2.73", "3.12", "2.69"],
              ["Тени выключены", "470.2", "2.13", "2.14", "2.10"],
              ["+4 точечных источника с тенями", "218.0", "4.59", "5.11", "4.52"],
              ["Свет полностью выключен (ambient)", "478.3", "2.09", "2.20", "2.04"],
          ])
    body(document, "Тени направленного света стоят около 0.6 мс на кадр (2.73 → 2.13 мс), а четыре "
                   "точечных источника с тенями добавляют почти 2 мс (2.68 → 4.59 мс) — это самый "
                   "дорогой режим. Полное отключение света даёт 2.09 мс, то есть всё освещение вместе "
                   "с тенями занимает около 0.6 мс, а основной вклад дают именно динамические тени "
                   "точечных источников. Для процедурного мира запекание недоступно, но вершинное AO "
                   "даёт дешёвое затенение без отдельных проходов.")

    # ---------------------------------------------------------------- 4
    heading(document, "4. Batching и occlusion culling")
    body(document, "Каждый чанк — отдельный меш с 12 подмешами (по материалам блоков), то есть до "
                   "12 draw calls на чанк; при 52 чанках это порядка 600 вызовов. Статический батчинг "
                   "и Umbra здесь неприменимы: меши создаются в рантайме, объекты не помечены "
                   "статическими, карта occlusion не запекается. GPU instancing тоже не помогает — "
                   "меши у чанков разные. Остаются уменьшение числа материалов (атлас), объединение "
                   "подмешей, LOD и отсечение по расстоянию.")
    body(document, "Замер occlusion culling: с включённым режимом 2.68 мс, с выключенным — 2.84 мс; "
                   "разница около 6 % лежит в пределах разброса между запусками и объясняется работой "
                   "куллинга HDRP, а не Umbra. Заметного выигрыша в этой сцене нет: отсекать нечего — "
                   "мир небольшой, а камера смотрит вдоль поверхности.")
    body(document, "Счётчики draw calls в standalone-билде недоступны (ProfilerRecorder в билде "
                   "не собирает счётчики рендера без подключённого профайлера), поэтому число вызовов "
                   "оценено по структуре сцены: 52 чанка × 12 подмешей.")

    # ---------------------------------------------------------------- 5
    heading(document, "5. Результаты и визуальное качество")
    table(document,
          ["Конфигурация", "FPS", "Кадр, мс", "p95, мс", "GPU, мс", "Треугольники"],
          [
              ["Без LOD", "366.9", "2.73", "3.12", "2.69", "101 636"],
              ["LOD включён", "373.3", "2.68", "3.08", "2.66", "47 598"],
              ["Occlusion culling выключен", "352.3", "2.84", "3.38", "2.81", "47 598"],
              ["Тени выключены", "470.2", "2.13", "2.14", "2.10", "47 598"],
              ["+4 точечных источника", "218.0", "4.59", "5.11", "4.52", "47 598"],
              ["Свет выключен (ambient)", "478.3", "2.09", "2.20", "2.04", "47 598"],
          ])
    body(document, "Разброс между запусками — около 5 %, поэтому выводы делались по разнице больше "
                   "8 %: это LOD по треугольникам, тени и дополнительные источники. Разница в occlusion "
                   "culling меньше погрешности и в этой сцене не значима.")

    add_picture(document, os.path.join(lab_dir, "captures_testscene", "baseline_lod_off.png"), 15.0)
    caption(document, "Рис. 1. TestScene без LOD: направленный свет с тенями, полный меш всех чанков")

    add_picture(document, os.path.join(lab_dir, "captures_testscene", "lod_on.png"), 15.0)
    caption(document, "Рис. 2. LOD включён: дальние чанки построены с шагом 2 блока, треугольников вдвое меньше")

    add_picture(document, os.path.join(lab_dir, "captures_testscene", "shadows_off.png"), 15.0)
    caption(document, "Рис. 3. Тени выключены: кадр на 22 % быстрее, но пропадает объём")

    add_picture(document, os.path.join(lab_dir, "captures_testscene", "extra_lights.png"), 15.0)
    caption(document, "Рис. 4. Четыре дополнительных точечных источника с тенями: самый дорогой режим")

    add_picture(document, os.path.join(lab_dir, "captures_testscene", "ambient_only.png"), 15.0)
    caption(document, "Рис. 5. Свет полностью выключен: минимальная стоимость, но сцена теряет освещение")

    heading(document, "Вывод")
    body(document, "В реальной сцене TestScene LOD чанков уменьшил число треугольников вдвое "
                   "(101 636 → 47 598) и дал около 2 % FPS: мир ограничен не геометрией, а тенями "
                   "и освещением. Отключение теней ускоряет кадр на 22 %, а четыре дополнительных "
                   "точечных источника с тенями замедляют его почти вдвое (2.68 → 4.59 мс) — тени "
                   "и число динамических источников остаются главными рычагами. Запекание света "
                   "для процедурных чанков неприменимо, поэтому в сцене используется реальное время "
                   "с вершинным AO. Batching и occlusion culling в текущем виде не дают эффекта: "
                   "меши создаются в рантайме, статический батчинг и Umbra не работают, а отсекать "
                   "в небольшом мире почти нечего. Для дальнейшей оптимизации стоит объединять "
                   "подмеши чанков (атлас материалов), включать LOD с более агрессивными порогами "
                   "и выносить расчёт теней на меньшее число источников.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
