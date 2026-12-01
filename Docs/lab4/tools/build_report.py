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
    para(document, "ЛАБОРАТОРНАЯ РАБОТА № 4", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=spacing)
    document.add_paragraph()
    para(document, "Дисциплина: Методы оптимизации игровых проектов", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "Тема: Оптимизация алгоритмов и логики игры",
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
        ("провести оптимизацию алгоритмов и логики игровых систем, научиться оценивать алгоритмическую "
         "сложность, реализовывать эффективные структуры данных, а также профилировать и ускорять "
         "работу игровых сценариев и событийных систем.", False),
    ])
    mixed(document, [
        ("Задание: ", True),
        ("реализовать прототип с поиском пути, сравнить A* и Dijkstra на одинаковых картах, применить "
         "сетчатую структуру для препятствий, измерить производительность при разных размерах карты "
         "и числе объектов, оптимизировать алгоритм (сократить проверки, применить кэширование и "
         "предварительную подготовку) и оформить отчёт с таблицами замеров.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    heading(document, "2. Прототип и структуры данных")
    body(document, "Прототип — сеточный лабиринт: карта 101×101 с препятствиями (26 % клеток), агент "
                   "перемещается к цели, путь подсвечивается, при достижении цели выбирается новая и "
                   "поиск повторяется. Карта хранится в GridMap как bool[] (1 — препятствие), что даёт "
                   "O(1) проверку проходимости и минимум памяти. Поиск реализован в Pathfinder: общие "
                   "для всех запросов массивы _g, _parent и _stamp. Метка _stamp увеличивается на каждом "
                   "запросе, поэтому не нужно очищать массивы между запросами — это убирает "
                   "аллокации и лишние проходы по карте.")
    body(document, "Открытое множество — двоичная мин-куча IntMinHeap с массивом позиций: "
                   "уменьшение ключа и удаление минимума выполняются за O(log n), а не поиском по "
                   "списку. Dijkstra и A* — один и тот же код: у Dijkstra эвристика равна нулю, у A* — "
                   "манхэттенское расстояние. Дополнительно реализованы кэш путей PathCache (словарь по "
                   "паре старт–цель) и FlowField — поле расстояний BFS от цели, по которому агент делает "
                   "шаг за O(1).")
    code(document, "while (!_heap.IsEmpty)\n"
                   "{\n"
                   "    int current = _heap.Pop();\n"
                   "    if (current == goal) { Reconstruct(start, goal, path); return true; }\n"
                   "\n"
                   "    LastExpanded++;\n"
                   "    for (int d = 0; d < 4; d++)\n"
                   "    {\n"
                   "        int next = ...;                       // сосед по сетке\n"
                   "        if (_map.IsBlocked(next)) continue;\n"
                   "        if (_stamp[next] == _currentStamp && _g[current] + 1 >= _g[next]) continue;\n"
                   "\n"
                   "        _stamp[next] = _currentStamp;         // без очистки массивов\n"
                   "        _g[next] = _g[current] + 1;\n"
                   "        _parent[next] = current;\n"
                   "        _heap.PushOrUpdate(next, _g[next] + Heuristic(next, goal));\n"
                   "    }\n"
                   "}")

    heading(document, "3. Сравнение A* и Dijkstra")
    body(document, "Оба алгоритма запускались на одинаковых картах (плотность препятствий 25 %, "
                   "50 запросов на размер, пары старт–цель выбирались из одной связной компоненты, "
                   "чтобы все запросы имели путь). Карты 50×50, 100×100, 200×200 и 400×400.")
    table(document,
          ["Карта", "Dijkstra, мс/запрос", "A*, мс/запрос", "Узлов Dijkstra", "Узлов A*"],
          [
              ["50×50", "0.134", "0.027", "1 560", "464"],
              ["100×100", "0.310", "0.044", "4 269", "428"],
              ["200×200", "1.460", "0.310", "8 404", "713"],
              ["400×400", "5.919", "0.680", "5 506", "459"],
          ])
    body(document, "A* быстрее Dijkstra в 5 раз на маленькой карте и в 8–9 раз на больших: эвристика "
                   "направляет поиск к цели, и A* раскрывает в 3–12 раз меньше узлов. Время Dijkstra "
                   "растёт вместе с площадью карты (0.134 → 5.919 мс), потому что он расходится "
                   "равномерно во все стороны; A* растёт медленнее и на 400×400 укладывается в 0.68 мс. "
                   "Сложность Dijkstra — O(E + V log V), A* в худшем случае такая же, но на практике "
                   "число раскрытых узлов определяется эвристикой и длиной пути.")

    heading(document, "4. Оптимизации: кэш, flow field, переиспользование памяти")
    body(document, "Кэш путей сохраняет найденный маршрут по паре (старт, цель): повторный запрос — "
                   "это поиск в словаре, а не обход карты. В замере 50 запросов, выполненных повторно, "
                   "заняли 0.000–0.005 мс на запрос против 0.027–0.680 мс у A*. Кэш помогает только при "
                   "повторяющихся запросах (например, патрулирование или повторные приказы) и требует "
                   "сброса при изменении карты.")
    body(document, "Flow field строит поле расстояний одним BFS от цели и раздаёт его всем агентам: "
                   "каждый шаг агента — O(1). Для 100 агентов с общей целью это 0.003–0.050 мс на "
                   "агента против 0.027–0.680 мс у A* на каждый запрос, то есть в 5–13 раз дешевле. "
                   "Если у агентов разные цели, поле нужно строить на каждую, и выигрыш исчезает.")
    table(document,
          ["Приём", "50×50", "100×100", "200×200", "400×400"],
          [
              ["A* (базовый)", "0.027", "0.044", "0.310", "0.680"],
              ["A* + кэш", "0.005", "0.000", "0.000", "0.000"],
              ["Flow field, 100 агентов", "0.003", "0.003", "0.015", "0.050"],
          ])
    body(document, "Переиспользование массивов и меток _stamp дало 0–8 КБ аллокаций на 50 запросов: "
                   "на каждый запрос не создаётся ни списков, ни словарей, поэтому GC не запускается. "
                   "Сокращение проверок достигается тем, что узел обновляется только при улучшении g, "
                   "а куча не содержит дубликатов.")

    heading(document, "5. Результаты и визуальное качество прототипа")
    add_picture(document, os.path.join(lab_dir, "captures", "maze_01.png"), 15.0)
    caption(document, "Рис. 1. Прототип: карта 101×101, маршрут агента (жёлтый), старт (зелёный) и цель (красный)")
    add_picture(document, os.path.join(lab_dir, "captures", "maze_02.png"), 15.0)
    caption(document, "Рис. 2. Агент прошёл часть маршрута; при достижении цели путь пересчитывается")
    body(document, "Визуально маршрут обходит препятствия и не срезает углы: поиск идёт по четырём "
                   "направлениям, поэтому путь состоит из горизонтальных и вертикальных участков. "
                   "На карте 101×101 пересчёт пути при смене цели занимает доли миллисекунды и "
                   "не влияет на плавность анимации.")

    heading(document, "Вывод")
    body(document, "Сравнение на одинаковых картах показало, что A* в 5–9 раз быстрее Dijkstra за счёт "
                   "эвристики: он раскрывает в 3–12 раз меньше узлов, и разрыв растёт с размером карты. "
                   "Двоичная куча с массивом позиций и переиспользуемые массивы с метками _stamp убирают "
                   "аллокации и лишние проходы, кэш путей ускоряет повторные запросы на порядки, а flow "
                   "field в 5–13 раз дешевле A* для группы агентов с общей целью. Для одиночных агентов "
                   "с разными целями оптимален A*; для толпы с общей целью — flow field; для повторяющихся "
                   "маршрутов — кэш. Ограничения: кэш требует инвалидации при изменении карты, а flow "
                   "field — отдельного поля на каждую цель.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
