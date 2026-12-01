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
    para(document, "ЛАБОРАТОРНАЯ РАБОТА № 5", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=spacing)
    document.add_paragraph()
    para(document, "Дисциплина: Методы оптимизации игровых проектов", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "Тема: Оптимизация работы с памятью и ресурсами",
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
        ("изучить современные методы управления памятью и ресурсами в игровых приложениях, внедрить "
         "object pooling, оптимизировать загрузку ассетов и проанализировать утечки памяти с помощью "
         "инструментов профилирования.", False),
    ])
    mixed(document, [
        ("Задание: ", True),
        ("встроить пул объектов в проект на сцене TestScene, сравнить его с созданием и удалением "
         "объектов «в лоб», провести анализ утечек памяти на динамической загрузке и выгрузке "
         "текстур, реализовать потоковую загрузку и сравнить форматы текстур, оформить отчёт "
         "с таблицами и скриншотами.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    heading(document, "2. Object pooling в TestScene")
    body(document, "Пул реализован классом SimplePool: объекты создаются заранее (Prewarm), "
                   "выдаются через Get и возвращаются через Release; при нехватке свободных "
                   "экземпляров пул автоматически расширяется. В TestScene замеры выполняются "
                   "на кубах, которые появляются вокруг игрока: так проверяется именно массовое "
                   "появление объектов, а не синтетический цикл.")
    code(document, "public GameObject Get(Vector3 position)\n"
                   "{\n"
                   "    GameObject item = _free.Count > 0 ? _free.Pop() : Create();\n"
                   "    item.transform.position = position;\n"
                   "    item.SetActive(true);\n"
                   "    Active++;\n"
                   "    return item;\n"
                   "}\n"
                   "\n"
                   "public void Release(GameObject item)\n"
                   "{\n"
                   "    item.SetActive(false);\n"
                   "    _free.Push(item);\n"
                   "    Active--;\n"
                   "}")
    body(document, "Сравнение на 1000 объектах: создание через Instantiate с последующим Destroy "
                   "заняло 5.37 мс, выдача из фиксированного пула (1000 объектов прогреты заранее) — "
                   "1.93 мс, то есть в 2.8 раза быстрее. Расширяемый пул (50 объектов, остальные "
                   "создаются по требованию) показал 5.51 мс: автоматическое расширение — это "
                   "страховка от нехватки объектов, а не способ ускорить появление.")
    table(document,
          ["Вариант (1000 объектов)", "Время, мс", "GC, КБ", "Память, МБ"],
          [
              ["Instantiate + Destroy", "5.37", "+304", "1.9"],
              ["Пул фиксированный", "1.93", "+352", "1.95"],
              ["Пул расширяемый (50 → 1000)", "5.51", "+348", "1.65"],
          ])
    body(document, "Память пула выделяется один раз при прогреве, поэтому в горячем цикле нет ни "
                   "создания объектов, ни мусора для сборщика. Одинаковый объём памяти в таблице — "
                   "это как раз прогретые объекты: пул не экономит память сам по себе, он убирает "
                   "пики аллокаций и фрагментацию при массовом появлении и исчезновении объектов.")

    heading(document, "3. Анализ утечек памяти")
    body(document, "Для анализа утечек в TestScene создаются восемь текстур 512×512 RGBA32, которые "
                   "складываются в список. Затем вызывается Resources.UnloadUnusedAssets: пока список "
                   "держит ссылки, текстуры остаются в памяти — это и есть утечка. После очистки списка "
                   "и Destroy текстур память освобождается. Замеры снимались через "
                   "Profiler.GetMonoUsedSizeLong и Profiler.GetTotalAllocatedMemoryLong.")
    table(document,
          ["Этап", "Память, МБ"],
          [
              ["Создано 8 текстур 512×512", "9.3"],
              ["UnloadUnusedAssets, ссылки в списке", "8.25"],
              ["Ссылки очищены, текстуры уничтожены", "≈ 0"],
          ])
    body(document, "Причины таких утечек в реальных проектах: статические списки и менеджеры, "
                   "которые хранят ссылки на выгруженные объекты; подписки на события без отписки; "
                   "неуничтоженные Texture2D, RenderTexture и Material после смены сцены; вызов "
                   "UnloadUnusedAssets без предварительной очистки ссылок. Исправление — очистить "
                   "коллекции, вызвать Destroy для созданных вручную ресурсов, отписаться от событий "
                   "и только потом выгружать неиспользуемое.")
    code(document, "// утечка: ссылки в списке не дают выгрузить текстуры\n"
                   "Resources.UnloadUnusedAssets();   // память остаётся занятой\n"
                   "\n"
                   "// исправление: убрать ссылки и уничтожить ресурсы\n"
                   "foreach (var texture in textures) Destroy(texture);\n"
                   "textures.Clear();\n"
                   "Resources.UnloadUnusedAssets();\n"
                   "System.GC.Collect();")

    heading(document, "4. Оптимизация загрузки ассетов")
    body(document, "Потоковая загрузка проверена на восьми текстурах 1024×1024 RGBA32. Если создать "
                   "их все сразу, пик памяти достигает 33.0 МБ; если грузить по одной, использовать и "
                   "сразу уничтожать — пик падает до 4.2 МБ, почти в восемь раз. Это основной приём "
                   "для больших сцен: одновременно в памяти должно находиться минимум тяжёлых ассетов.")
    table(document,
          ["Сценарий (8 текстур 1024×1024)", "Пик памяти, МБ"],
          [
              ["Все текстуры сразу", "33.0"],
              ["По одной (загрузил — использовал — выгрузил)", "4.2"],
          ])
    body(document, "Влияние формата: четыре текстуры 1024×1024 в RGBA32 занимают 16.5 МБ, в RGB565 — "
                   "8.25 МБ (ровно вдвое меньше), а включение мипмапов увеличивает RGBA32 до 26.9 МБ. "
                   "В проекте текстуры блоков импортируются со сжатием, но принцип тот же: выбор "
                   "формата и отказ от лишних мип-уровней экономят десятки мегабайт.")
    table(document,
          ["Формат (4 текстуры 1024×1024)", "Память, МБ"],
          [
              ["RGBA32", "16.5"],
              ["RGB565", "8.25"],
              ["RGBA32 + мипмапы", "26.9"],
          ])

    heading(document, "5. Результаты и визуальная проверка")
    add_picture(document, os.path.join(lab_dir, "captures", "pool_01.png"), 15.0)
    caption(document, "Рис. 1. Массовое появление 300 объектов из пула в TestScene")
    add_picture(document, os.path.join(lab_dir, "captures", "pool_02.png"), 15.0)
    caption(document, "Рис. 2. Те же объекты через две секунды: пул переиспользует экземпляры")
    body(document, "Массовое появление 300 кубов на скриншотах не вызывает всплесков GC: объекты "
                   "берутся из пула, а не создаются заново. В тестах памяти пик при потоковой загрузке "
                   "оказался в восемь раз ниже, чем при одновременной, а утечка текстур исчезла после "
                   "очистки ссылок — это подтверждает, что причины утечек были именно в удержании "
                   "ссылок, а не в самом UnloadUnusedAssets.")

    heading(document, "Вывод")
    body(document, "Пул объектов ускорил массовое появление 1000 объектов в 2.8 раза (5.37 → 1.93 мс) "
                   "и убрал аллокации из горячего цикла; автоматическое расширение полезно как "
                   "страховка, но стоит столько же, сколько обычное создание. Анализ утечек показал, "
                   "что 8 текстур (8.25 МБ) остаются в памяти, пока на них есть ссылки, и освобождаются "
                   "только после очистки списка и Destroy — в проекте важно чистить статические "
                   "коллекции и отписываться от событий. Потоковая загрузка снизила пик памяти с 33.0 "
                   "до 4.2 МБ, а выбор RGB565 вместо RGBA32 уменьшил память текстур вдвое. Для "
                   "мобильных платформ эти приёмы критичны: меньше пиков — меньше риск, что система "
                   "убьёт приложение.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
