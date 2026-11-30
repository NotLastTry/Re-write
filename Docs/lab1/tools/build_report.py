#!/usr/bin/env python3
"""Отчёт по ЛР №1 в простом оформлении (по образцу РМП_Нагорнов_А.В._ЛР1.docx).

Запуск:
    python build_report.py <каталог_lab1> <выходной_docx>

В отчёте только текст и скриншоты Unity Profiler — без таблиц и графиков.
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


def set_no_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement("w:{0}".format(edge))
        element.set(qn("w:val"), "none")
        element.set(qn("w:sz"), "0")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "auto")
        borders.append(element)
    tbl_pr.append(borders)


def set_cell_no_borders(cell):
    tc_pr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement("w:{0}".format(edge))
        element.set(qn("w:val"), "nil")
        borders.append(element)
    tc_pr.append(borders)


def make_floating(drawing, pos_h_emu=-3810, pos_v_emu=104775):
    """Превращает вставленную картинку в плавающую (как логотип в образце)."""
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
         align=None, indent=None, underline=False, space_before=0, space_after=0, line_spacing=1.5):
    item = document.add_paragraph()
    run = item.add_run(text)
    run.bold = bold
    run.italic = italic
    run.underline = underline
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


def mixed_paragraph(document, parts, indent=1.25, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    """parts: список (текст, bold) — позволяет выделить «Цель:»/«Задание:»."""
    item = document.add_paragraph()
    item.alignment = align
    item.paragraph_format.first_line_indent = Cm(indent)
    item.paragraph_format.line_spacing = 1.5
    item.paragraph_format.space_after = Pt(0)
    for text, bold in parts:
        run = item.add_run(text)
        run.bold = bold
        run.font.size = Pt(14)
        run.font.name = "Times New Roman"
    return item


def add_picture(document, path, width_cm=16.0):
    document.add_picture(path, width=Cm(width_cm))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.paragraphs[-1].paragraph_format.first_line_indent = Cm(0)


def caption(document, text):
    item = document.add_paragraph()
    item.alignment = WD_ALIGN_PARAGRAPH.CENTER
    item.paragraph_format.first_line_indent = Cm(0)
    item.paragraph_format.space_after = Pt(10)
    run = item.add_run(text)
    run.font.size = Pt(14)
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

    para(document, "ЛАБОРАТОРНАЯ РАБОТА № 1", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    document.add_paragraph()
    para(document, "Дисциплина: Методы оптимизации игровых проектов", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "Тема: Анализ типичных проблем производительности и работа с профайлерами "
                   "Unity Profiler", bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)

    document.add_paragraph()

    para(document, "Выполнил(а): студент(ка) группы ____231-339______",
         bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Нагорнов А.В.", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "(Фамилия И.О.)", size=8, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Дата, подпись ______30.11.26______  ___________",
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


def heading(document, text):
    item = document.add_paragraph()
    item.paragraph_format.first_line_indent = Cm(0)
    item.paragraph_format.space_before = Pt(10)
    item.paragraph_format.space_after = Pt(2)
    item.paragraph_format.line_spacing = 1.15
    run = item.add_run(text)
    run.bold = True
    run.font.size = Pt(14)
    run.font.name = "Times New Roman"
    return item


def body(document, text):
    return mixed_paragraph(document, [(text, False)])


def build(lab_dir, output_path):
    document = Document()
    style_document(document)
    logo_path = os.path.join(lab_dir, "assets", "logo.png")
    title_page(document, logo_path)
    document.add_page_break()

    mixed_paragraph(document, [
        ("Цель: ", True),
        ("научиться использовать Unity Profiler для поиска и анализа узких мест производительности "
         "и предложить методы их устранения.", False),
    ])
    mixed_paragraph(document, [
        ("Задание: ", True),
        ("открыть сцену TestScene проекта Re-write, запустить игру, снять профиль в Unity Profiler, "
         "найти просадки кадров, определить их причины, составить список проблем и предложить методы "
         "устранения. Оптимизацию в этой ветке не выполнять: ветка MOIP остаётся базовой, "
         "оптимизированная версия находится в отдельной ветке проекта.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    heading(document, "2. Учебный проект и сцена")
    body(document, "Для работы использован готовый учебный проект Re-write (ветка MOIP) — учебный "
                   "воксельный движок. Сцена Assets/TestScene.unity содержит три объекта: VoxelEngine, "
                   "Directional Light и префаб Player с CharacterController и камерой. Мир строится во "
                   "время игры из чанков 32×32×32 блока (по высоте 128 блоков, то есть четыре чанка): "
                   "радиус стриминга — 2 колонки (13 колонок вокруг игрока), одна колонка за кадр. "
                   "На каждый чанк приходится 12 материалов и MeshCollider, поэтому основной интерес "
                   "представляют стриминг и генерация мира, а не рендер. Сцена не требует дополнительной "
                   "подготовки: при запуске мир загружается, игрок ставится на поверхность, включаются "
                   "вода и подводный туман.")

    heading(document, "3. Запуск сцены и Unity Profiler")
    body(document, "Сцена запущена в режиме Play Mode. Profiler открыт через Window → Analysis → "
                   "Profiler; включены модули CPU Usage, GPU Usage, Rendering, Memory и Physics, "
                   "дополнительно использовалась иерархия вызовов CPU (скрипты). Вкладки показывают: "
                   "CPU — время главного и рендер-потока и иерархию вызовов; GPU — время кадра на GPU; "
                   "Rendering — Batches, SetPass calls, треугольники и вершины; Memory — общую память "
                   "и GC-аллокации по кадрам; Physics — Physics.Simulate и память физики. Для глубокого "
                   "анализа велась запись .raw (открывается в Profile Analyzer) и разбирался кадр "
                   "в Frame Debugger.")

    heading(document, "4. Профилирование сцены")
    body(document, "Профиль снимался по повторяемому сценарию: 5 секунд в покое, затем телепорт на "
                   "256 блоков (выгрузка 13 старых колонок и загрузка 12 новых) и 3 секунды правки "
                   "блоков. В покое кадр занимает в среднем 5.7 мс (p95 7.3 мс, около 174 FPS в "
                   "редакторе), GPU — около 1 мс, память стабильна. Просадка № 1 — телепорт: кадр "
                   "длиной 997 мс, из которых 968.7 мс приходится на PlayerLoop; 10 кадров из 285 "
                   "длиннее 100 мс, и в них проходит 2187 мс из 3969 мс — 55 % времени фазы, средний "
                   "FPS падает до 71.8. Просадка № 2 — правка блоков: 35–70 мс на кадр (p95 35.9 мс). "
                   "Состояние просадок: время сосредоточено в VoxelEngine.Update, растут GC-аллокации "
                   "(3.1 МБ за кадр, около 2.6 МБ на колонку), а GPU в это время простаивает (1–2 мс). "
                   "То есть просадки вызваны скриптами генерации, а не рендером.")

    add_picture(document, os.path.join(lab_dir, "captures", "profiler_spike.png"), 16.0)
    caption(document, "Рис. 1. Окно Unity Profiler на кадре-пике: 727 мс, PlayerLoop 703.8 мс, "
                      "GC 3.1 МБ, время сосредоточено в VoxelEngine.Update")

    add_picture(document, os.path.join(lab_dir, "captures", "profiler_only.png"), 16.0)
    caption(document, "Рис. 2. Unity Profiler: модули CPU/GPU/Rendering/Memory и таймлайн всего замера")

    heading(document, "5. Анализ вкладок Profiler и выявленные проблемы")
    body(document, "Анализ вкладок показал следующее. CPU: в кадре-пике почти всё время лежит в "
                   "VoxelEngine.Update (self 699.7 мс) — это синхронная генерация колонок (рельеф, "
                   "пещеры, структуры, четыре меша и коллайдеры) и выгрузка дальних колонок (52 вызова "
                   "Chunk.OnDestroy). Rendering: около 30 SetPass calls, 115–126 тыс. треугольников, "
                   "GPU около 1 мс — узким местом не является. Physics: Physics.Simulate невелик "
                   "(до 1 мс), но перезапекание MeshCollider при пересборке меша выполняется на главном "
                   "потоке. Memory: на колонку приходится около 2.6 МБ GC-аллокаций, пики достигают "
                   "4.7 МБ за кадр.")
    body(document, "Список выявленных проблем:")
    body(document, "а) синхронная генерация колонки целиком в одном кадре (до 997 мс);")
    body(document, "б) выгрузка дальних колонок и пересборка соседних мешей в том же кадре;")
    body(document, "в) GC-аллокации: массивы высот и биомов, списки мешей, новые GameObject и Mesh "
                   "на каждый чанк;")
    body(document, "г) правка блока пересобирает весь меш чанка и заново запекает MeshCollider "
                   "(35–70 мс);")
    body(document, "д) расстановка структур перебирает площадь колонки с запасом и на каждой клетке "
                   "запрашивает высоту и биом;")
    body(document, "е) периодические кадры 30–37 мс в покое (2.4 % кадров дольше 16.7 мс) — GC "
                   "и служебная работа редактора.")

    heading(document, "6. Предложенные методы устранения")
    body(document, "В этой ветке (MOIP) код не изменялся: она остаётся базовым замером «до», "
                   "а перечисленные меры реализованы в отдельной оптимизированной ветке проекта. "
                   "Предложенные методы:")
    body(document, "а) ранний выход в StructureGenerator: сначала дешёвый хэш-бросок редкости, "
                   "и только при попадании в порог — запрос высоты и биома;")
    body(document, "б) пул чанков и переиспользование временных массивов высот, биомов и колонки;")
    body(document, "в) обновление мешей соседних колонок без повторного запекания PhysX-коллайдера;")
    body(document, "г) локальные выборки блоков и кэш назначения материалов, корректный расчёт AO;")
    body(document, "д) бюджет генерации по времени и вынос тяжёлых расчётов в Burst-джобы;")
    body(document, "е) частичная пересборка меша при правке блоков и отложенный кукинг коллайдера.")
    body(document, "Дополнительные инструменты: Frame Debugger (145 событий кадра — depth prepass, "
                   "GBuffer, motion vectors, SSAO и четыре прохода теней), запись .raw для Profile "
                   "Analyzer и снимки памяти Memory Profiler.")

    heading(document, "Вывод")
    body(document, "Unity Profiler позволил локализовать узкие места. В покое игра укладывается "
                   "в бюджет кадра, но синхронная генерация и выгрузка колонок дают кадры до 997 мс, "
                   "а правка блока — 35–70 мс. Рендер производительность не ограничивает. Причины "
                   "просадок — скрипты генерации мира и работа с памятью; предложенные методы "
                   "устранения реализованы в отдельной оптимизированной ветке проекта.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
