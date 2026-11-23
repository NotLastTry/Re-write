#!/usr/bin/env python3
"""Сборка отчёта по ЛР №1 (ветка MOIP, только профилирование) в .docx.

Запуск:
    python build_report.py <каталог_lab1> <выходной_docx>

Данные берутся из charts/stats.json и charts/stages.csv, картинки — из charts и captures.
"""

import json
import os
import sys

import pandas as pd
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

STAGE_TITLES = {
    "steady": "Спокойный обзор",
    "traversal": "Телепорт 256 блоков",
    "editing": "Правка блоков",
}


def set_cell_shading(cell, color):
    shading = OxmlElement("w:shd")
    shading.set(qn("w:val"), "clear")
    shading.set(qn("w:color"), "auto")
    shading.set(qn("w:fill"), color)
    cell._tc.get_or_add_tcPr().append(shading)


def style_document(document):
    style = document.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    style.paragraph_format.line_spacing = 1.25
    style.paragraph_format.space_after = Pt(4)

    for level in range(1, 4):
        heading = document.styles["Heading {0}".format(level)]
        heading.font.name = "Times New Roman"
        heading.font.color.rgb = RGBColor(0x1F, 0x1F, 0x1F)
        heading.font.size = Pt(16 - level * 2)
        heading.font.bold = True

    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(1.5)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)


def add_page_numbers(document):
    paragraph = document.sections[0].footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar"); begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    end = OxmlElement("w:fldChar"); end.set(qn("w:fldCharType"), "end")
    run._r.append(begin); run._r.append(instr); run._r.append(end)
    run.font.size = Pt(10)


def p(document, text="", bold=False, italic=False, align=None, size=None, space_after=None):
    item = document.add_paragraph()
    run = item.add_run(text)
    run.bold = bold
    run.italic = italic
    if size:
        run.font.size = Pt(size)
    if align is not None:
        item.alignment = align
    if space_after is not None:
        item.paragraph_format.space_after = Pt(space_after)
    return item


def bullet(document, text):
    item = document.add_paragraph(style="List Bullet")
    item.add_run(text)
    item.paragraph_format.space_after = Pt(2)
    return item


def add_table(document, headers, rows, widths=None, font_size=9.5, header_fill="D9E2F3"):
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader"); header.set(qn("w:val"), "true"); tr_pr.append(header)
    header_cells = table.rows[0].cells
    for index, header in enumerate(headers):
        header_cells[index].text = ""
        run = header_cells[index].paragraphs[0].add_run(header)
        run.bold = True
        run.font.size = Pt(font_size)
        header_cells[index].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
        set_cell_shading(header_cells[index], header_fill)
    for row in rows:
        new_row = table.add_row()
        cant = OxmlElement("w:cantSplit"); new_row._tr.get_or_add_trPr().append(cant)
        cells = new_row.cells
        for index, value in enumerate(row):
            cells[index].text = ""
            run = cells[index].paragraphs[0].add_run(str(value))
            run.font.size = Pt(font_size)
            cells[index].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    if widths:
        for row in table.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)
    document.add_paragraph().paragraph_format.space_after = Pt(2)
    return table


def add_figure(document, path, caption, width_cm=16.0):
    if not os.path.exists(path):
        p(document, "[нет файла: {0}]".format(os.path.basename(path)), italic=True)
        return
    document.add_picture(path, width=Cm(width_cm))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph = document.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = caption_paragraph.add_run(caption)
    run.italic = True
    run.font.size = Pt(10)
    caption_paragraph.paragraph_format.space_after = Pt(8)


def build(lab_dir, output_path):
    stats = json.load(open(os.path.join(lab_dir, "charts", "stats.json"), encoding="utf-8"))
    stages = {item["phase"]: item for item in stats["stages"]}
    steady = stages["steady"]
    traversal = stages["traversal"]
    editing = stages["editing"]
    spikes = stats["spikes"]

    document = Document()
    style_document(document)
    add_page_numbers(document)

    # ---------------------------------------------------------------- титул
    for _ in range(6):
        document.add_paragraph()
    p(document, "МЕТОДЫ ОПТИМИЗАЦИИ ИГРОВЫХ ПРОЕКТОВ", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12)
    document.add_paragraph()
    p(document, "ЛАБОРАТОРНАЯ РАБОТА №1", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=20)
    p(document, "Анализ типичных проблем производительности\nи работа с профайлерами Unity Profiler",
      bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14)
    document.add_paragraph()
    document.add_paragraph()
    p(document, "Проект: Re-write (воксельный движок)", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(document, "Ветка: MOIP (базовая, без оптимизаций)", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(document, "Сцена: Assets/TestScene.unity", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(document, "Версия Unity: 6000.5.9f1, HDRP 17.5.0", align=WD_ALIGN_PARAGRAPH.CENTER)
    p(document, "Стенд: AMD Ryzen 7 7800X3D, 32 ГБ ОЗУ, NVIDIA GeForce RTX 3060 12 ГБ, Windows 11",
      align=WD_ALIGN_PARAGRAPH.CENTER)
    document.add_paragraph()
    p(document, "2026 г.", align=WD_ALIGN_PARAGRAPH.CENTER)
    document.add_page_break()

    # ---------------------------------------------------------------- цель
    document.add_heading("1. Цель работы", level=1)
    p(document, "Научиться использовать Unity Profiler для поиска и анализа узких мест, а также предложить "
                "методы их устранения.")
    p(document, "Задачи:")
    bullet(document, "изучить типичные проблемы производительности игровых проектов (высокая загрузка CPU/GPU, "
                     "просадки FPS, GC и память, физика, загрузка ресурсов);")
    bullet(document, "снять профиль реальной сцены проекта и найти моменты просадок;")
    bullet(document, "разобрать вкладки Profiler и выделить узкие места;")
    bullet(document, "предложить методы устранения; оптимизация кода в этой ветке не выполняется — "
                     "она вынесена в отдельную ветку проекта.")

    # ---------------------------------------------------------------- стенд
    document.add_heading("2. Стенд и инструменты", level=1)
    p(document, "Замеры выполнялись в редакторе Unity 6000.5.9f1 (HDRP 17.5.0) на рабочей станции: "
                "AMD Ryzen 7 7800X3D (8 ядер / 16 потоков), 32 ГБ ОЗУ, NVIDIA GeForce RTX 3060 12 ГБ, Windows 11. "
                "Профилирование запускалось в режиме Play через MCP-подключение к редактору, поэтому в кадровое "
                "время входит и служебная работа редактора (EditorLoop) — это отмечено в выводах.")
    p(document, "Использованные инструменты и вкладки:")
    bullet(document, "Unity Profiler: CPU Usage (главный и рендер-потоки, иерархия вызовов), GPU Usage, "
                     "Rendering, Memory, Physics, скрипты;")
    bullet(document, "ProfilerRecorder + FrameTimingManager — программное снятие счётчиков (CPU Main Thread/"
                     "Render Thread Frame Time, GPU Frame Time, PlayerLoop, GC Allocated In Frame, "
                     "Triangles Count, SetPass Calls Count, Physics.Simulate);")
    bullet(document, "запись .raw в Profiler (файл можно открыть в Profile Analyzer для сравнения кадров);")
    bullet(document, "Frame Debugger — разбор проходов отрисовки кадра (145 событий: depth prepass, GBuffer, "
                     "motion vectors, SSAO, четыре прохода теней);")
    bullet(document, "собственный сниматель на C# (через MCP execute_code): пишет покадровый CSV со счётчиками "
                     "Profiler и сам проходит сценарий, чтобы замеры были воспроизводимыми.")

    # ---------------------------------------------------------------- сцена
    document.add_heading("3. Характеристика проекта и сцены", level=1)
    p(document, "Re-write — учебный воксельный движок. Мир строится во время игры из чанков 32×32×32 блока "
                "(по высоте 128 блоков, то есть 4 чанка), блоки процедурные:")
    bullet(document, "рельеф — fBm-шум, domain warp, ridged-горы и клеточно-автоматная осыпь (Burst-джобы);")
    bullet(document, "3D-плотность — нависания и карнизы (в сцене включена);")
    bullet(document, "пещеры — трёхмерный клеточный автомат; структуры — деревья, кактусы, валуны;")
    bullet(document, "стриминг — радиус 2 колонки (13 колонок вокруг игрока), 1 колонка за кадр, "
                     "выгрузка колонок за пределами радиуса 3;")
    bullet(document, "рендер — 12 материалов/сабмешей на чанк (HDRP/Lit и Shader Graph блоков);")
    bullet(document, "физика — MeshCollider на каждый чанк, игрок на CharacterController.")
    p(document, "Сцена TestScene содержит три объекта: VoxelEngine, Directional Light и префаб Player. "
                "Мир создаётся целиком в рантайме, поэтому профилировать нужно именно стриминг и генерацию.")

    # ---------------------------------------------------------------- методика
    document.add_heading("4. Методика измерений", level=1)
    p(document, "Сценарий замера повторяет типичную игровую нагрузку и выполняется автоматически:")
    bullet(document, "спокойный обзор (5 с) — мир загружен, игрок удерживается над поверхностью;")
    bullet(document, "телепорт на 256 блоков — выгрузка старых 13 колонок и загрузка 12 новых;")
    bullet(document, "правка блоков (3 с) — установка/удаление блока каждые 150 мс, то есть пересборка меша "
                     "и перезапекание коллайдера.")
    p(document, "Каждый кадр сниматель пишет в CSV: время кадра по стенным часам, память, GC-аллокации и "
                "счётчики ProfilerRecorder. Счётчики Profiler отдают значение предыдущего кадра, поэтому при "
                "анализе они сдвинуты по корреляции с временем кадра — иначе пик 997 мс «приписывался» бы "
                "следующему кадру.")
    p(document, "Выполнено два прогона. Первый использовался для скриншотов Profiler и игры, но его кадры "
                "правки блоков оказались загрязнены работой редактора (снятие скриншотов, переключение окон). "
                "Второй прогон — чистый: во время замера редактор не трогали, скриншоты не снимались. "
                "В отчёт вошли данные второго прогона, скриншоты Profiler — из первого (кадр 1446).")

    # ---------------------------------------------------------------- результаты
    document.add_heading("5. Результаты профилирования", level=1)
    p(document, "Сводка по этапам (чистый прогон, 1558 кадров):", bold=True, space_after=4)
    rows = []
    for phase in ("steady", "traversal", "editing"):
        item = stages[phase]
        rows.append([
            STAGE_TITLES[phase],
            item["frames"],
            "{0:.2f}".format(item["wall_s"]),
            "{0:.1f}".format(item["fps"]),
            "{0:.2f}".format(item["dt_avg"]),
            "{0:.2f}".format(item["dt_p50"]),
            "{0:.2f}".format(item["dt_p95"]),
            "{0:.1f}".format(item["dt_max"]),
            "{0:.1f}".format(item["over_16_7_pct"]),
            item["columns"],
            "{0:.1f}".format(item["gc_mb"]),
        ])
    add_table(document,
              ["Этап", "Кадров", "Длит., с", "FPS", "avg, мс", "p50, мс", "p95, мс", "max, мс",
               "> 16.7 мс, %", "Колонок", "GC, МБ"],
              rows, widths=[3.1, 1.3, 1.3, 1.3, 1.4, 1.4, 1.4, 1.5, 1.9, 1.5, 1.4], font_size=8.5)

    p(document, "Общая картина: в покое сцена укладывается в 7 мс (p95), но на телепорте появляется кадр "
                "длиной {0:.0f} мс, после которого идут кадры по 100–200 мс. В правке блоков каждый акт "
                "установки/удаления даёт кадр 35–70 мс.".format(traversal["dt_max"]))

    add_figure(document, os.path.join(lab_dir, "charts", "01_timeline.png"),
               "Рис. 1. Профиль кадров: покой → телепорт (пик 997 мс) → правка блоков", 16.0)

    p(document, "Из {0} кадров фазы телепорта {1} кадров длиннее 100 мс, и в них прошло {2:.0f} мс из {3:.0f} мс — "
                "то есть больше половины времени фазы приходится на 10 «тяжёлых» кадров. Остальные кадры "
                "короткие (медиана 4.8 мс). Это классическая картина синхронной генерации «по одной колонке "
                "за кадр».".format(traversal["frames"], 10, 2187, 3969))

    add_figure(document, os.path.join(lab_dir, "charts", "02_phases.png"),
               "Рис. 2. Среднее, p95 и максимум времени кадра по этапам", 14.0)

    p(document, "Счётчики Profiler по этапам (медианы/средние):", bold=True, space_after=4)
    counter_rows = []
    for phase in ("steady", "traversal", "editing"):
        item = stages[phase]
        counter_rows.append([
            STAGE_TITLES[phase],
            "{0:.2f}".format(item.get("cpu_main_avg", 0)),
            "{0:.2f}".format(item.get("cpu_main_p95", 0)),
            "{0:.2f}".format(item.get("gpu_avg", 0)),
            "{0:.2f}".format(item.get("player_p95", 0)),
            "{0:.3f}".format(item.get("physics_p95", 0)),
            int(item["triangles_median"]),
            int(item["setpass_median"]),
        ])
    add_table(document,
              ["Этап", "CPU main avg, мс", "CPU main p95, мс", "GPU avg, мс", "PlayerLoop p95, мс",
               "Physics p95, мс", "Треугольники", "SetPass"],
              counter_rows, widths=[3.2, 2.2, 2.2, 1.9, 2.2, 1.9, 2.1, 1.5], font_size=8.5)

    p(document, "Топ кадров-пиков (после выравнивания счётчиков):", bold=True, space_after=4)
    spike_rows = []
    for index, spike in enumerate(spikes[:8], start=1):
        spike_rows.append([
            index,
            "{0:.2f}".format(spike["t"]),
            STAGE_TITLES.get(spike["phase"], spike["phase"]),
            "{0:.1f}".format(spike["dt_ms"]),
            "{0:.1f}".format(spike["player_ms"]) if spike["player_ms"] is not None else "—",
            "{0:.2f}".format(spike["gpu_ms"]) if spike["gpu_ms"] is not None else "—",
            "{0:.2f}".format(spike["gc_mb"]),
        ])
    add_table(document, ["№", "t, с", "Этап", "Кадр, мс", "PlayerLoop, мс", "GPU, мс", "GC, МБ"],
              spike_rows, widths=[0.9, 1.5, 3.2, 1.8, 2.6, 1.8, 1.8], font_size=8.5)

    add_figure(document, os.path.join(lab_dir, "charts", "03_memory.png"),
               "Рис. 3. GC-аллокации по кадрам и память (в редакторе в счётчик попадает и работа редактора)", 16.0)

    add_figure(document, os.path.join(lab_dir, "charts", "04_rendering.png"),
               "Рис. 4. Модуль Rendering: треугольники и SetPass calls (медиана по 31 кадру)", 15.0)

    add_figure(document, os.path.join(lab_dir, "charts", "05_editing.png"),
               "Рис. 5. Правка блоков: кадры с пересборкой меша и перезапеканием коллайдера", 16.0)

    p(document, "Окно Profiler на кадре-пике: 727 мс, PlayerLoop 703.8 мс, GC 3.1 МБ, GPU 26.6 мс. "
                "В иерархии кадра время целиком лежит в VoxelEngine.Update (self 699.7 мс), а также видно "
                "множество вызовов Chunk.OnDestroy — это выгрузка старых колонок при телепорте.")
    add_figure(document, os.path.join(lab_dir, "captures", "profiler_spike.png"),
               "Рис. 6. Unity Profiler: выбран кадр-пик 727 мс, видно время PlayerLoop и GC-аллокации", 16.5)
    add_figure(document, os.path.join(lab_dir, "captures", "profiler_only.png"),
               "Рис. 7. Unity Profiler: модули CPU/GPU/Rendering/Memory и таймлайн всего замера", 16.5)

    add_figure(document, os.path.join(lab_dir, "captures", "shot_01_steady.png"),
               "Рис. 8. Сцена TestScene в режиме Play (воксельный мир, вода, пляж)", 15.5)

    # ---------------------------------------------------------------- проблемы
    document.add_heading("6. Выявленные проблемы", level=1)
    add_table(document,
              ["№", "Проблема", "Где видно", "Метрика", "Метод устранения"],
              [
                  ["1", "Синхронная генерация колонки в Update: 4 чанка, рельеф, пещеры, структуры, меши, "
                        "коллайдеры — всё в одном кадре",
                   "VoxelEngine.Update, World.CreateColumn", "пик 997 мс (PlayerLoop 968.7 мс), "
                                                             "10 кадров > 100 мс", "Разбить генерацию на этапы между кадрами, "
                                                                                   "бюджет по времени, вынести меши в джобы"],
                  ["2", "Выгрузка дальних колонок в том же кадре: 52 Chunk.OnDestroy и пересборка соседей",
                   "VoxelEngine.UnloadDistant, Chunk.OnDestroy", "в кадре-пике видно десятки Chunk.OnDestroy",
                   "Отложенная выгрузка, пул чанков, пересборка соседей без запекания коллайдеров"],
                  ["3", "GC-аллокации на колонку: массивы высот/биомов, списки мешей, новые GameObject/Mesh",
                   "World.CreateColumn, Chunk", "2.6 МБ/колонку, пики 4.7 МБ/кадр",
                   "Пул чанков и переиспользование массивов, NativeArray для мешей"],
                  ["4", "Правка блока пересобирает весь меш чанка и перезапекает MeshCollider",
                   "World.SetBlock, Chunk.RebuildMesh", "p95 35.9 мс, max 71 мс на кадр",
                   "Частичная пересборка меша, отложенный кукинг коллайдера, отдельный слой для правок"],
                  ["5", "Расстановка структур перебирает площадь колонки с запасом и на каждой клетке "
                        "запрашивает высоту и биом",
                   "StructureGenerator.Place", "входит в 100–200 мс кадры стриминга",
                   "Ранний выход по дешёвому хэш-броску редкости до шумовых запросов"],
                  ["6", "Генерация 3D-плотности и пещер — самые тяжёлые части колонки",
                   "DensityGenerator.FillColumn, CaveGenerator.Carve", "входят в кадры 100–200 мс",
                   "Считать в Burst-джобах с запасом на кадр, кэшировать границы чанков"],
                  ["7", "В покое периодические кадры 30–37 мс (2.4 % кадров > 16.7 мс) при среднем 5.7 мс",
                   "GC/редактор", "max 37 мс в покое", "Проверить на билде: часть фона — EditorLoop и Profiler"],
              ],
              widths=[0.7, 6.0, 3.7, 3.6, 4.4], font_size=8.2)

    # ---------------------------------------------------------------- методы
    document.add_heading("7. Предложенные методы устранения", level=1)
    p(document, "Код в этой ветке не меняется: ниже — рекомендации, которые уже реализованы в отдельной "
                "оптимизированной ветке проекта и могут быть перенесены сюда.")
    bullet(document, "Ранний выход в StructureGenerator: сначала дешёвый хэш-бросок редкости, и только при "
                     "попадании в порог — запрос высоты и биома (снимает большую часть стоимости структур).")
    bullet(document, "Пул чанков и переиспользование временных массивов высот/биомов/колонки: меньше "
                     "GC-аллокаций и никаких Destroy/Instantiate при стриминге.")
    bullet(document, "При пересборке соседних колонок обновлять только меш, без повторного запекания "
                     "PhysX-коллайдера: на стыке меняются единичные грани.")
    bullet(document, "Локальные выборки блоков (SampleBlock) и кэш назначения материалов; корректный AO по "
                     "локальным координатам.")
    bullet(document, "Бюджет генерации по времени (а не «одна колонка за кадр»), вынос тяжёлых частей в "
                     "Burst-джобы и перенос сборки мешей на NativeArray.")
    bullet(document, "Для правки блоков — частичная пересборка (только затронутые грани) и отложенный "
                     "кукинг коллайдера.")

    # ---------------------------------------------------------------- выводы
    document.add_heading("8. Выводы", level=1)
    bullet(document, "Unity Profiler и счётчики ProfilerRecorder позволили локализовать проблему: в покое "
                     "сцена укладывается в 7 мс (p95), а на телепорте появляется кадр 997 мс, в котором "
                     "PlayerLoop занимает 968.7 мс — это синхронная генерация и выгрузка колонок.")
    bullet(document, "10 кадров из 285 в фазе телепорта длиннее 100 мс, и в них проходит 2187 мс из 3969 мс "
                     "(55 % времени фазы). Средний FPS на телепорте — 71.8 при 174 в покое.")
    bullet(document, "Правка блока стоит 35–70 мс на кадр: полная пересборка меша чанка и перезапекание "
                     "MeshCollider — заметная проблема для геймплея.")
    bullet(document, "Рендер не является узким местом: около 30 SetPass calls, 115–126 тыс. треугольников "
                     "(медиана), GPU ~1 мс; Frame Debugger показывает 145 событий кадра, включая четыре "
                     "прохода теней и SSAO.")
    bullet(document, "Основные направления оптимизации — структуры, пул чанков, отказ от запекания "
                     "коллайдеров соседей и бюджет генерации; они вынесены в отдельную ветку, чтобы эта "
                     "ветка оставалась базовым замером «до».")

    # ---------------------------------------------------------------- приложение
    document.add_heading("Приложение А. Файлы и воспроизведение", level=1)
    p(document, "Артефакты замера:")
    bullet(document, "Docs/lab1/captures/frames_clean.csv — покадровые метрики чистого прогона;")
    bullet(document, "Docs/lab1/captures/summary_clean.txt — сводка по этапам;")
    bullet(document, "Docs/lab1/captures/profiler_spike.png, profiler_only.png — скриншоты окна Profiler;")
    bullet(document, "Docs/lab1/captures/shot_01..03.png — кадры сцены из Game View;")
    bullet(document, "Docs/lab1/charts — графики и таблицы, собранные analyze_editor_capture.py.")
    p(document, "Запись .raw для Profile Analyzer лежит вне репозитория: "
                "C:\\Addons\\Work\\Unity\\Projects\\lr1-raw\\ (файлы lr1.raw, lr1_clean.raw, lr2.raw). "
                "Их можно открыть в Unity Profiler кнопкой Load или в Profile Analyzer.")
    p(document, "Повторение: открыть Assets/TestScene.unity, включить в Profiler модули CPU/GPU/Rendering/"
                "Memory/Physics, нажать Play и запустить сниматель (Python-скрипт анализа — "
                "Docs/lab1/tools/analyze_editor_capture.py; отчёт собирается build_report.py).", size=11)

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
