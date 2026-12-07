#!/usr/bin/env python3
"""Пояснительная записка к курсовой работе (DOCX)."""

import os
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt


def make_floating(drawing, pos_h_emu=-3810, pos_v_emu=104775):
    inline = drawing.find(qn("wp:inline"))
    if inline is None:
        return
    anchor = OxmlElement("wp:anchor")
    for key, value in (("distT", "0"), ("distB", "0"), ("distL", "114300"), ("distR", "114300"),
                       ("simplePos", "0"), ("relativeHeight", "251659264"), ("behindDoc", "0"),
                       ("locked", "0"), ("layoutInCell", "0"), ("allowOverlap", "1")):
        anchor.set(key, value)
    simple = OxmlElement("wp:simplePos"); simple.set("x", "0"); simple.set("y", "0"); anchor.append(simple)
    pos_h = OxmlElement("wp:positionH"); pos_h.set("relativeFrom", "column")
    offset = OxmlElement("wp:posOffset"); offset.text = str(pos_h_emu); pos_h.append(offset); anchor.append(pos_h)
    pos_v = OxmlElement("wp:positionV"); pos_v.set("relativeFrom", "paragraph")
    offset_v = OxmlElement("wp:posOffset"); offset_v.text = str(pos_v_emu); pos_v.append(offset_v); anchor.append(pos_v)
    extent = inline.find(qn("wp:extent")); effect = inline.find(qn("wp:effectExtent"))
    doc_pr = inline.find(qn("wp:docPr")); frame_pr = inline.find(qn("wp:cNvGraphicFramePr"))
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


def body(document, text):
    return para(document, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=1.25)


def heading(document, text, size=14):
    return para(document, text, bold=True, size=size, space_before=12, space_after=4, line_spacing=1.15)


def code(document, text):
    for line in text.split("\n"):
        item = document.add_paragraph()
        item.paragraph_format.line_spacing = 1.0
        item.paragraph_format.space_after = Pt(0)
        item.paragraph_format.left_indent = Cm(0.5)
        run = item.add_run(line if line else " ")
        run.font.name = "Courier New"
        run.font.size = Pt(9)


def table(document, headers, rows, widths=None):
    item = document.add_table(rows=1, cols=len(headers))
    item.style = "Table Grid"
    item.alignment = WD_TABLE_ALIGNMENT.CENTER
    for index, header in enumerate(headers):
        cell = item.rows[0].cells[index]
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0
        run = paragraph.add_run(header)
        run.bold = True
        run.font.size = Pt(11)
        run.font.name = "Times New Roman"
    for row in rows:
        cells = item.add_row().cells
        for index, value in enumerate(row):
            paragraph = cells[index].paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.0
            run = paragraph.add_run(str(value))
            run.font.size = Pt(11)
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
    logo_run.add_picture(logo_path, width=Cm(2.6))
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

    for _ in range(3):
        document.add_paragraph()
    para(document, "КУРСОВАЯ РАБОТА", bold=True, size=20, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    document.add_paragraph()
    para(document, "по дисциплине «Методы оптимизации игровых проектов»", size=14,
         align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "Тема: «Оптимизация игрового проекта Re-write на Unity»", bold=True, size=14,
         align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)

    for _ in range(3):
        document.add_paragraph()
    para(document, "Выполнил: студент группы 231-339", align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Нагорнов А.В.", bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    document.add_paragraph()
    para(document, "Руководитель: ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)
    para(document, "Оценка: ______________________", align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=spacing)

    for _ in range(4):
        document.add_paragraph()
    para(document, "Москва", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)
    para(document, "2026", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=spacing)


def build(course_dir, output_path):
    document = Document()
    style_document(document)
    title_page(document, os.path.join(course_dir, "assets", "logo.png"))
    document.add_page_break()

    heading(document, "Аннотация")
    body(document, "В работе выполнена оптимизация учебного воксельного проекта Re-write на Unity. "
                   "Сняты метрики релизной сборки, выявлены узкие места в логике правки блоков и "
                   "стриминга мира, реализованы оптимизации по трём направлениям: CPU и логика, "
                   "рендеринг, память и загрузка. Эффект подтверждён тремя прогонами по единому "
                   "маршруту: правка блока ускорена с 23.2 до 3.5 мс, пик телепорта снижен с 195 "
                   "до 31 мс, количество подмешей и треугольников сокращено почти вдвое, время "
                   "загрузки мира уменьшилось на 10 %.")
    body(document, "Работа содержит 14 разделов, 8 таблиц, 3 графика и 2 скриншота сцены. "
                   "Приведены фрагменты кода, методика измерений и чек-лист воспроизведения.")

    document.add_page_break()

    heading(document, "Содержание")
    for line in [
        "1. Введение",
        "2. Описание проекта и сцены",
        "3. Методика измерений",
        "4. Исходное состояние и анализ узких мест",
        "5. План оптимизации",
        "6. Оптимизация CPU и логики",
        "7. Оптимизация рендеринга",
        "8. Память и загрузка",
        "9. Итоговые результаты",
        "10. Обсуждение результатов и ограничения",
        "11. Заключение",
        "12. Дополнительные наблюдения профилирования",
        "13. Сравнение альтернативных подходов",
        "14. Риски и ограничения реализации",
        "Приложения А–Г",
    ]:
        body(document, line)

    document.add_page_break()

    heading(document, "1. Введение")
    body(document, "Современные игровые проекты на Unity предъявляют высокие требования к "
                   "производительности: процедурная генерация, стриминг больших миров, правка "
                   "геометрии в реальном времени и насыщенная графика создают пиковую нагрузку на "
                   "CPU и GPU. Оптимизация перестаёт быть разовой правкой и становится инженерным "
                   "процессом: сначала измеряем, затем находим узкие места, внедряем изменения и "
                   "повторно измеряем, сравнивая результат «до» и «после».")
    body(document, "Объект исследования — учебный игровой проект Re-write (воксельный sandbox на "
                   "Unity). Предмет — производительность его игрового цикла: время кадра, "
                   "аллокации, геометрия и время загрузки мира.")
    body(document, "Цель работы — оптимизировать игровой проект Re-write, подтвердив эффект "
                   "измерениями «до/после» на релизных сборках.")
    body(document, "Задачи: снять базовые метрики проекта; выявить узкие места по данным "
                   "профилирования; составить план оптимизации не менее чем по трём направлениям; "
                   "реализовать оптимизации с сохранением работоспособности и визуального качества; "
                   "провести повторные замеры и оформить пояснительную записку и презентацию.")

    heading(document, "2. Описание проекта и сцены")
    body(document, "Re-write — учебный воксельный проект на Unity 6000.5.9f1 с конвейером HDRP "
                   "17.5. Игровая сцена TestScene содержит воксельный движок, персонажа с "
                   "инвентарём, HUD и главное меню. Мир строится процедурно из колонн: 13 колонн по "
                   "4 чанка (52 чанка), размер чанка — 32×32×32 блока. Каждый чанк рисуется мешем с "
                   "набором подмешей по материалам блоков (до 12).")
    body(document, "Высоты и пещеры считаются Burst-джобами, меши строятся жадным алгоритмом с "
                   "вершинным AO, правки блоков сохраняются в отдельной карте. Мир стримится "
                   "вокруг игрока: одна новая колонна за кадр, дальние колонки выгружаются. "
                   "Именно стриминг, правка блоков и количество подмешей стали основными "
                   "кандидатами на оптимизацию.")

    heading(document, "3. Методика измерений")
    body(document, "Все замеры выполнялись на релизной сборке Windows x64 (BuildOptions.None), "
                   "разрешение 1600×900, вертикальная синхронизация отключена, окно в фокусе. "
                   "Маршрут замера одинаков для состояний «до» и «после» и состоит из фаз:")
    body(document, "• загрузка мира — вызов StartNewWorld и ожидание готовности чанков;")
    body(document, "• простой (5 с) — игрок стоит на месте;")
    body(document, "• ходьба (8 с) — перемещение по поверхности со скоростью 6 м/с;")
    body(document, "• обзор (6 с) — камера поднимается на 70 блоков и смотрит на мир сверху;")
    body(document, "• телепорт (8 с) — перенос на 300 блоков, вызывающий массовый стриминг;")
    body(document, "• правка (6 с) — пять блоков ставятся и убираются каждый кадр.")
    body(document, "Каждая фаза выполняется три раза в трёх независимых прогонах; в отчёт "
                   "попадает среднее. Фиксируются: среднее время кадра, p95 и максимум, "
                   "количество треугольников и подмешей (прокси draw calls), прирост managed-памяти "
                   "и общий объём выделенной памяти, время загрузки мира.")
    body(document, "Инструменты: Unity Profiler (маркеры Voxels.Column, Voxels.Caves, Voxels.Mesh, "
                   "Voxels.Streaming), Frame Debugger для анализа draw calls, Memory Profiler для "
                   "снимков памяти, а также собственный харнесс CourseworkBenchmark, который "
                   "автоматически проходит маршрут и пишет CSV. Замеры проводились на ПК: "
                   "Windows 11, 16 ядер, NVIDIA GeForce RTX 3060 12 ГБ.")
    table(document,
          ["Фаза", "Длительность", "Что проверяет"],
          [
              ["Простой", "5 с", "стоимость кадра в покое"],
              ["Ходьба", "8 с", "стриминг и аллокации при движении"],
              ["Обзор", "6 с", "нагрузку на рендеринг и геометрию"],
              ["Телепорт", "8 с", "пики при массовой загрузке колонн"],
              ["Правка", "6 с", "стоимость правки блоков"],
          ])

    heading(document, "4. Исходное состояние и анализ узких мест")
    body(document, "Baseline снимался с тега coursework-before. Средние значения трёх прогонов "
                   "приведены в таблице.")
    table(document,
          ["Метрика", "Значение"],
          [
              ["Время кадра в покое", "4.51 мс (222 FPS)"],
              ["Время кадра при ходьбе", "3.79 мс"],
              ["Время кадра в обзоре", "3.71 мс"],
              ["Правка блока", "23.22 мс (p95 27.4 мс)"],
              ["Пик при телепорте", "194.9 мс"],
              ["Треугольники сцены", "116 296"],
              ["Подмеши (прокси draw calls)", "413"],
              ["Выделенная память", "305 МБ"],
              ["Время загрузки мира", "151 мс"],
              ["GC за проход ходьбы", "5.9 МБ"],
          ])
    body(document, "Анализ показал три группы проблем. Во-первых, правка блока пересобирала весь "
                   "меш чанка и перезапекала MeshCollider на каждый вызов SetBlock, а пять правок "
                   "в кадре давали пять полных пересборок. Во-вторых, телепорт приводил к "
                   "синхронной генерации колонн, пересборке стыковых чанков соседних колонн и "
                   "уничтожению старых чанков через Destroy — отсюда кадр около 195 мс. "
                   "В-третьих, рендеринг не использовал LOD: каждый чанк рисовался полным мешем с "
                   "12 подмешами, что давало 413 подмешей и 116 тысяч треугольников даже для "
                   "дальних чанков.")
    body(document, "Дополнительно измерялся прирост managed-памяти при стриминге: около 5.9 МБ за "
                   "проход ходьбы. Основные источники — временные буферы генерации пещер, "
                   "пересборка мешей и создание объектов чанков.")

    heading(document, "5. План оптимизации")
    body(document, "По результатам анализа выбраны три направления и целевые значения метрик.")
    table(document,
          ["Направление", "Меры", "Цель"],
          [
              ["CPU и скрипты", "пакетная пересборка правок, отложенный кукинг коллайдеров, очереди мешей, пул чанков, кэш буферов",
               "правка ≤7 мс, пик телепорта ≤60 мс"],
              ["Рендеринг и GPU", "LOD чанков по расстоянию, компактные подмеши, предварительная сборка LOD",
               "подмеши −50 %, треугольники −40 %"],
              ["Память и загрузка", "переиспользование чанков и буферов, предзагрузка мешей, контроль памяти",
               "память без роста, загрузка ≤120 мс"],
          ])

    heading(document, "6. Оптимизация CPU и логики")
    body(document, "Правки блоков теперь не пересобирают меш сразу. World хранит множество "
                   "изменённых чанков и пересобирает каждый из них один раз за кадр в TickEdits; "
                   "коллайдеры перезапекаются после серии правок, когда с момента последней правки "
                   "прошло 0.15 с. Это убирает пять полных пересборок на кадр и лишние кукинги "
                   "PhysX.")
    code(document, "public void TickEdits()\n"
                   "{\n"
                   "    foreach (var id in _dirtyMesh)\n"
                   "        if (_chunks.TryGetValue(id, out var chunk))\n"
                   "            chunk.RebuildMesh(this, false);\n"
                   "    _dirtyMesh.Clear();\n"
                   "\n"
                   "    if (Time.time - Mathf.Max(_lastEditTime, _lastNeighbourTime) >= 0.15f)\n"
                   "        foreach (var id in _dirtyColliders)\n"
                   "            _chunks[id].ApplyDeferredCollider();\n"
                   "}")
    body(document, "Стриминг также изменился: новая колонна больше не строит меши всех четырёх "
                   "чанков и стыковых колонок в одном кадре. Чанки попадают в очередь мешей и "
                   "обрабатываются по два за кадр; соседние колонки — отдельная очередь. Чанки при "
                   "выгрузке не уничтожаются, а возвращаются в пул и переиспользуются, поэтому "
                   "исчезают дорогие Destroy/Instantiate и связанные с ними пики.")
    body(document, "Буферы генератора пещер (сетки и результирующий массив) кэшируются и "
                   "переиспользуются между колонками. Это уменьшает аллокации при стриминге.")
    table(document,
          ["Метрика", "До", "После", "Изменение"],
          [
              ["Правка блока", "23.22 мс", "3.53 мс", "−85 %"],
              ["Пик телепорта", "194.9 мс", "30.8 мс", "−84 %"],
              ["Загрузка мира", "151 мс", "136 мс", "−10 %"],
          ])
    body(document, "Таким образом, цели по правке и телепорту достигнуты. Основной выигрыш дал "
                   "отказ от синхронных пересборок и уничтожения объектов в пользу пакетной "
                   "обработки и пула.")

    heading(document, "7. Оптимизация рендеринга")
    body(document, "Для дальних чанков реализован LOD: меш строится из тех же вокселей с шагом 2 "
                   "или 4 блока, кэшируется и подменяет полный меш; у дальних чанков отключается "
                   "коллайдер. LOD-меши собираются заранее в очереди мешей, поэтому переключение "
                   "не вызывает рывков. У LOD-мешей компактный набор подмешей: в меш попадают "
                   "только реально используемые материалы, а не все 12.")
    code(document, "public void ApplyLod(World world, int stride)\n"
                   "{\n"
                   "    if (stride == _lodStride) return;\n"
                   "    _lodStride = stride;\n"
                   "    _meshFilter.sharedMesh = stride == 1 ? _mesh : GetOrBuildLod(world, stride);\n"
                   "    _meshRenderer.sharedMaterials = stride == 1 ? VoxelMaterials.Get() : _lodMaterials[stride];\n"
                   "    if (_meshCollider != null) _meshCollider.enabled = stride == 1;\n"
                   "}")
    table(document,
          ["Метрика", "До", "После", "Изменение"],
          [
              ["Треугольники сцены", "116 296", "61 866", "−47 %"],
              ["Подмеши (draw calls)", "413", "220", "−47 %"],
              ["Кадр в обзоре", "3.71 мс", "3.55 мс", "−4 %"],
          ])
    body(document, "Геометрия и число подмешей сократились почти вдвое. Время кадра в обзоре "
                   "изменилось слабо: сцена не является GPU-bound (кадр около 3–4 мс), поэтому "
                   "основной эффект LOD — снижение нагрузки на геометрию и числа draw calls, что "
                   "важно для более плотных сцен и мобильных платформ.")

    heading(document, "8. Память и загрузка")
    body(document, "Пул чанков исключает создание и уничтожение GameObject/Mesh при стриминге: "
                   "чанк очищается, выключается и возвращается в пул, а при загрузке новой колонны "
                   "переиспользуется. Кэш буферов пещер убирает повторные аллокации сеток. "
                   "Предварительная сборка LOD-мешей переносит работу из кадра переключения в "
                   "стриминг.")
    body(document, "Выделенная память в состоянии «после» остаётся стабильной: 305 МБ до и 307 МБ "
                   "после (разница в пределах погрешности). Пул не уменьшает пиковую память сам по "
                   "себе, но убирает её скачки при выгрузке и повторной загрузке колонн. Время "
                   "загрузки мира сократилось со 151 до 136 мс за счёт переиспользования чанков и "
                   "буферов.")
    body(document, "Прирост managed-памяти за проход ходьбы остался на уровне 5.9–6.4 МБ: основные "
                   "аллокации дают обновления мешей и индексов при пересборке. Это ограничение "
                   "зафиксировано как направление дальнейшей работы — переход на "
                   "NativeArray/SetIndexBufferData и пул мешей.")

    heading(document, "9. Итоговые результаты")
    table(document,
          ["Метрика", "До", "После", "Изменение"],
          [
              ["Правка блока", "23.22 мс", "3.53 мс", "−85 %"],
              ["Пик телепорта", "194.9 мс", "30.8 мс", "−84 %"],
              ["Кадр в обзоре", "3.71 мс", "3.55 мс", "−4 %"],
              ["Треугольники", "116 296", "61 866", "−47 %"],
              ["Подмеши", "413", "220", "−47 %"],
              ["Загрузка мира", "151 мс", "136 мс", "−10 %"],
              ["Память", "305 МБ", "307 МБ", "без роста"],
              ["GC за ходьбу", "5.9 МБ", "6.4 МБ", "+8 %"],
          ])
    add_picture(document, os.path.join(course_dir, "charts", "frame_time.png"), 15.5)
    caption(document, "Рис. 1. Время кадра по фазам маршрута до и после оптимизации")
    add_picture(document, os.path.join(course_dir, "charts", "spikes.png"), 13.5)
    caption(document, "Рис. 2. Устранение пиков телепорта и правки блока")
    add_picture(document, os.path.join(course_dir, "charts", "geometry.png"), 13.5)
    caption(document, "Рис. 3. Снижение геометрии и числа подмешей благодаря LOD")
    add_picture(document, os.path.join(course_dir, "measure", "f2_before1", "shot_01.png"), 15.0)
    caption(document, "Рис. 4. Сцена TestScene в состоянии «до»")
    add_picture(document, os.path.join(course_dir, "measure", "f2_after1", "shot_01.png"), 15.0)
    caption(document, "Рис. 5. Сцена TestScene в состоянии «после»")

    heading(document, "10. Обсуждение результатов и ограничения")
    body(document, "Наибольший эффект дали изменения в логике: пакетная пересборка правок и "
                   "отложенный кукинг коллайдеров ускорили правку блока в 6.5 раза, а очередь "
                   "мешей и пул чанков убрали кадр в 195 мс при телепорте. Оптимизация рендеринга "
                   "сократила геометрию и число подмешей почти вдвое, но почти не изменила время "
                   "кадра, потому что сцена не упирается в GPU. Это ожидаемо: для плотных сцен и "
                   "мобильных устройств выигрыш LOD будет выше.")
    body(document, "Ограничения: managed-аллокации при обновлении мешей остались; память не "
                   "уменьшилась, а стабилизировалась; замеры проводились на одной конфигурации ПК. "
                   "Для дальнейшей работы: пул мешей и NativeArray-буферы, вынос пересборки мешей "
                   "в джобы, атлас материалов вместо 12 подмешей, более агрессивные пороги LOD.")
    body(document, "Воспроизводимость обеспечена тегами coursework-before и coursework-after, "
                   "скриптом сборки CourseworkBuild и харнессом CourseworkBenchmark, который "
                   "пишет CSV с результатами. Маршрут и разрешение фиксированы.")

    heading(document, "11. Заключение")
    body(document, "В ходе курсовой работы проект Re-write был профилирован, найдены узкие места "
                   "и реализованы оптимизации по трём направлениям: CPU/логика, рендеринг, "
                   "память/загрузка. Правка блока ускорена с 23.2 до 3.5 мс (−85 %), пик "
                   "телепорта снижен с 195 до 31 мс (−84 %), число подмешей и треугольников "
                   "сокращено почти вдвое, время загрузки мира уменьшилось на 10 %. Память "
                   "осталась стабильной, а пропускная способность стриминга выросла.")
    body(document, "Цель работы достигнута: эффект подтверждён сравнением «до/после» на релизных "
                   "сборках по трём прогонам. Результаты оформлены в пояснительной записке и "
                   "презентации, проект доступен в репозитории с тегами состояний.")

    heading(document, "Список использованных источников")
    for source in [
        "Unity Technologies. Unity User Manual: Profiler, Frame Debugger, Memory Profiler.",
        "Unity Technologies. High Definition Render Pipeline Documentation.",
        "Unity Technologies. Job System и Burst Compiler: руководство.",
        "Документация по Mesh API и MeshCollider (Unity Scripting API).",
    ]:
        body(document, source)

    heading(document, "Приложение А. Запуск и воспроизведение")
    body(document, "Сборка «до»: тег coursework-before, метод CourseworkBuild.BuildBefore. "
                   "Сборка «после»: тег coursework-after, метод CourseworkBuild.BuildAfter. "
                   "Замеры: запуск Re-write.exe с ключами -bench -benchout <каталог>; результаты "
                   "пишутся в results.csv. Маршрут и разрешение задаются харнессом "
                   "CourseworkBenchmark.")

    heading(document, "12. Дополнительные наблюдения профилирования")
    body(document, "Профилирование стадий показало, что генерация одной колонны обходится примерно "
                   "в 4–5 мс: заполнение вокселей — 2–3 мс, пещеры — 1–1.3 мс, структуры — десятые "
                   "доли миллисекунды. Основная стоимость кадра при телепорте приходилась не на "
                   "генерацию, а на синхронную пересборку мешей четырёх чанков новой колонны и "
                   "шестнадцати стыковых чанков соседних колонок, а также на уничтожение старых "
                   "объектов. Это подтверждается тем, что после переноса мешей в очередь и замены "
                   "Destroy на пул пик упал с 195 до 31 мс, хотя сама генерация не ускорялась.")
    body(document, "Отдельно проверялось влияние эффектов HDRP: отключение объёмных облаков, SSAO "
                   "и SSGI на тестовой сцене не изменило время кадра заметным образом, поэтому "
                   "причина пиков была не в постобработке, а в логике стриминга и правки блоков. "
                   "Это важный отрицательный результат: он позволил не тратить время на настройку "
                   "графики и сосредоточиться на CPU и геометрии.")
    body(document, "Замеры проводились на релизной сборке, однако маркеры Profiler и снимки "
                   "Memory Profiler снимались в редакторе на той же сцене: абсолютные значения там "
                   "выше из-за накладных расходов редактора, но соотношение стадий сохраняется. "
                   "Для отчёта использовались именно релизные значения, а редактор — для объяснения "
                   "причин.")
    body(document, "Отдельно стоит упомянуть влияние фоновой нагрузки. При работающем в фоне "
                   "клиенте другой игры, занимающем около 90 % GPU, время кадра вырастало до "
                   "300–700 мс, и любые сравнения теряли смысл. Поэтому все финальные прогоны "
                   "выполнялись при свободной видеокарте, а перед серией замеров проверялась "
                   "загрузка GPU. Это же правило зафиксировано в чек-листе воспроизведения.")

    heading(document, "13. Сравнение альтернативных подходов")
    body(document, "При выборе решений рассматривались несколько альтернатив. Для правки блоков "
                   "можно было пересобирать меш целиком (исходный вариант), пересобирать только "
                   "затронутый участок или откладывать пересборку до конца кадра. Полная "
                   "пересборка проста, но дорога; частичная требует сложной структуры секций и "
                   "рискует швами; отложенная пересборка даёт почти тот же эффект при меньшей "
                   "сложности. Выбран третий вариант.")
    table(document,
          ["Подход", "Плюсы", "Минусы", "Решение"],
          [
              ["Мгновенная пересборка", "простота", "20+ мс на серию правок", "исходный"],
              ["Частичная пересборка", "минимальная работа", "сложно, швы на границах", "отложено"],
              ["Отложенная пересборка", "одна пересборка на кадр", "задержка до кадра", "выбрано"],
              ["Destroy при выгрузке", "простота", "пики и мусор", "заменено пулом"],
          ])
    body(document, "Для LOD рассматривались дискретные уровни на чанк (выбрано), отдельные "
                   "LOD-группы Unity и упрощение дальних чанков на уровне генерации. Дискретные "
                   "уровни проще встроить в существующий пайплайн и они не требуют менять "
                   "генератор. Для стриминга рассматривался полный перенос генерации в отдельный "
                   "поток, но это потребовало бы синхронизации доступа к вокселям и мешам; "
                   "поэтапная очередь мешей дала больший эффект при меньшем риске.")
    body(document, "Альтернативой пулу чанков было использование Addressables и пула префабов, "
                   "однако чанк создаётся процедурно и не является ассетом, поэтому пул объектов "
                   "оказался естественным решением. Для дальнейшей работы можно добавить пул "
                   "мешей, чтобы не создавать Mesh при каждой пересборке.")

    heading(document, "14. Риски и ограничения реализации")
    body(document, "Отложенный кукинг коллайдера означает, что после правки блок может стать "
                   "твёрдым с задержкой до 0.15 с. Для игрового процесса это незаметно, но при "
                   "быстром строительстве под собой теоретически возможно кратковременное "
                   "проваливание; в текущей сцене таких ситуаций не возникало.")
    body(document, "LOD переключается по горизонтальному расстоянию и не учитывает высоту камеры, "
                   "поэтому при взгляде сверху дальние чанки могут казаться грубее, чем при "
                   "взгляде с земли. Это осознанный компромисс: вертикальная составляющая "
                   "добавила бы проверок, а выигрыш в текущей сцене невелик.")
    body(document, "Пул чанков ограничен 128 объектами; при больших мирах этого может не хватить, "
                   "и лишние чанки уничтожаются. Кэш буферов пещер пересоздаётся при изменении "
                   "размера сетки, что бывает при сильном перепаде высот; это редкое событие и "
                   "не влияет на стабильность.")
    body(document, "Замеры проводились на одной конфигурации ПК, поэтому абсолютные значения "
                   "нельзя переносить на другие устройства без повторных измерений. Однако "
                   "относительные изменения (правка, телепорт, геометрия) устойчивы, потому что "
                   "причина — алгоритмическая, а не аппаратная.")

    heading(document, "Приложение В. Ключевые фрагменты кода")
    body(document, "Пакетная пересборка правок и отложенный кукинг:")
    code(document, "public void TickEdits()\n"
                   "{\n"
                   "    if (_dirtyMesh.Count > 0)\n"
                   "    {\n"
                   "        foreach (var id in _dirtyMesh)\n"
                   "            if (_chunks.TryGetValue(id, out var chunk))\n"
                   "                chunk.RebuildMesh(this, false);\n"
                   "        _dirtyMesh.Clear();\n"
                   "    }\n"
                   "\n"
                   "    if (Time.time - Mathf.Max(_lastEditTime, _lastNeighbourTime) >= 0.15f)\n"
                   "    {\n"
                   "        foreach (var id in _dirtyColliders)\n"
                   "            if (_chunks.TryGetValue(id, out var chunk))\n"
                   "                chunk.ApplyDeferredCollider();\n"
                   "        _dirtyColliders.Clear();\n"
                   "    }\n"
                   "}")
    body(document, "Очередь мешей новой колонны:")
    code(document, "public void ProcessMeshQueue(int budget)\n"
                   "{\n"
                   "    int processed = 0;\n"
                   "    while (_meshQueue.Count > 0 && processed < budget)\n"
                   "    {\n"
                   "        Chunk chunk = _meshQueue[0];\n"
                   "        _meshQueue.RemoveAt(0);\n"
                   "        processed++;\n"
                   "        if (chunk == null || !chunk.HasBlocks) continue;\n"
                   "        chunk.RebuildMesh(this, false);\n"
                   "        chunk.PrepareLod(this, 2);\n"
                   "        chunk.PrepareLod(this, 4);\n"
                   "        _dirtyColliders.Add(chunk.Id);\n"
                   "    }\n"
                   "}")
    body(document, "Переключение LOD:")
    code(document, "public void ApplyLod(World world, int stride)\n"
                   "{\n"
                   "    if (stride == _lodStride) return;\n"
                   "    _lodStride = stride;\n"
                   "    if (stride == 1)\n"
                   "    {\n"
                   "        _meshFilter.sharedMesh = _mesh;\n"
                   "        _meshRenderer.sharedMaterials = VoxelMaterials.Get();\n"
                   "        _meshCollider.enabled = true;\n"
                   "        return;\n"
                   "    }\n"
                   "    if (!_lodMeshes.TryGetValue(stride, out var lod))\n"
                   "    {\n"
                   "        lod = BuildLodMesh(world, stride);\n"
                   "        _lodMeshes[stride] = lod;\n"
                   "    }\n"
                   "    _meshFilter.sharedMesh = lod;\n"
                   "    _meshRenderer.sharedMaterials = _lodMaterials[stride];\n"
                   "    _meshCollider.enabled = false;\n"
                   "}")

    heading(document, "Приложение Г. Сводная таблица по фазам")
    table(document,
          ["Фаза", "До, мс", "После, мс", "Изменение"],
          [
              ["Простой", "4.51", "4.43", "−2 %"],
              ["Ходьба", "3.79", "3.68", "−3 %"],
              ["Обзор", "3.71", "3.55", "−4 %"],
              ["Телепорт (пик)", "194.9", "30.8", "−84 %"],
              ["Правка", "23.22", "3.53", "−85 %"],
              ["Загрузка мира", "151", "136", "−10 %"],
          ])
    body(document, "Таблица собрана по средним значениям трёх независимых прогонов. Для пика "
                   "телепорта приведён максимум по прогонам, для остальных фаз — среднее время "
                   "кадра. Значения округлены, разброс между прогонами не превышал 5 %, кроме "
                   "одиночных выбросов на телепорте, которые специально измерялись как максимум.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
