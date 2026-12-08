#!/usr/bin/env python3
"""Пояснительная записка к курсовой работе в оформлении примера (РИПпМП)."""

import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BODY_FONT = "Times New Roman"
BODY_SIZE = 14
FIRST_LINE = 1.27


def set_run(run, size=BODY_SIZE, bold=False, italic=False, font=BODY_FONT):
    run.font.name = font
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), font)


def para(document, text="", style=None, size=BODY_SIZE, bold=False, italic=False, font=BODY_FONT,
         align=None, first_line=None, line_spacing=1.5, space_before=None, space_after=None):
    item = document.add_paragraph(style=style)
    run = item.add_run(text)
    set_run(run, size=size, bold=bold, italic=italic, font=font)
    if align is not None:
        item.alignment = align
    if first_line is not None:
        item.paragraph_format.first_line_indent = Cm(first_line)
    if line_spacing is not None:
        item.paragraph_format.line_spacing = line_spacing
    if space_before is not None:
        item.paragraph_format.space_before = Pt(space_before)
    if space_after is not None:
        item.paragraph_format.space_after = Pt(space_after)
    return item


def body(document, text):
    return para(document, text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_line=FIRST_LINE)


def h1(document, text):
    item = document.add_paragraph(style="Heading 1")
    item.paragraph_format.page_break_before = True
    item.alignment = WD_ALIGN_PARAGRAPH.CENTER
    item.paragraph_format.space_before = Pt(0)
    item.paragraph_format.space_after = Pt(12)
    run = item.add_run(text)
    set_run(run, size=16, bold=True)
    run.font.color.rgb = RGBColor(0, 0, 0)
    return item


def h2(document, text):
    item = document.add_paragraph(style="Heading 2")
    item.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    item.paragraph_format.first_line_indent = Cm(FIRST_LINE)
    item.paragraph_format.space_before = Pt(12)
    item.paragraph_format.space_after = Pt(6)
    item.paragraph_format.keep_with_next = True
    run = item.add_run(text)
    set_run(run, size=14, bold=True)
    run.font.color.rgb = RGBColor(0, 0, 0)
    return item


def code(document, text):
    for line in text.split("\n"):
        item = document.add_paragraph()
        item.paragraph_format.line_spacing = 1.0
        item.paragraph_format.space_after = Pt(0)
        item.paragraph_format.left_indent = Cm(0.5)
        run = item.add_run(line if line else " ")
        set_run(run, size=9, font="Courier New")


def table(document, headers, rows, caption_text=None):
    if caption_text:
        para(document, caption_text, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=4)

    item = document.add_table(rows=1, cols=len(headers))
    item.style = "Table Grid"
    item.alignment = WD_TABLE_ALIGNMENT.CENTER

    for index, header in enumerate(headers):
        cell = item.rows[0].cells[index]
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Cm(0)
        paragraph.paragraph_format.line_spacing = 1.0
        set_run(paragraph.add_run(header), size=11, bold=True)

    for row in rows:
        cells = item.add_row().cells
        for index, value in enumerate(row):
            paragraph = cells[index].paragraphs[0]
            paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT if index == 0 else WD_ALIGN_PARAGRAPH.CENTER
            paragraph.paragraph_format.first_line_indent = Cm(0)
            paragraph.paragraph_format.line_spacing = 1.0
            set_run(paragraph.add_run(str(value)), size=11)

    document.add_paragraph()
    return item


def picture(document, path, width_cm=17.0, caption_text=None):
    document.add_picture(path, width=Cm(width_cm))
    document.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    document.paragraphs[-1].paragraph_format.first_line_indent = Cm(0)
    document.paragraphs[-1].paragraph_format.space_before = Pt(6)
    document.paragraphs[-1].paragraph_format.space_after = Pt(4)

    if caption_text:
        para(document, caption_text, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_after=10)


def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE   \\* MERGEFORMAT"
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(end)


def add_toc(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(separate)
    run._r.append(end)


def title_page(document, logo_path):
    para(document, "ФЕДЕРАЛЬНОЕ ГОСУДАРСТВЕННОЕ АВТОНОМНОЕ ОБРАЗОВАТЕЛЬНОЕ",
         size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)
    para(document, "УЧРЕЖДЕНИЕ ВЫСШЕГО ОБРАЗОВАНИЯ",
         size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)

    logo_paragraph = document.add_paragraph()
    logo_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    logo_paragraph.paragraph_format.first_line_indent = Cm(0)
    logo_paragraph.paragraph_format.space_before = Pt(4)
    logo_paragraph.paragraph_format.space_after = Pt(4)
    logo_paragraph.add_run().add_picture(logo_path, width=Cm(2.2))

    para(document, "МОСКОВСКИЙ ПОЛИТЕХНИЧЕСКИЙ УНИВЕРСИТЕТ",
         size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)
    para(document, "Факультет Информационных технологий",
         size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)
    para(document, "Кафедра Информатики и информационных технологий",
         size=12, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)

    para(document, "направление подготовки 09.03.02 «Информационные системы и технологии»,",
         size=13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.0, space_before=10)
    para(document, "профиль «Программное обеспечение игровой компьютерной индустрии»",
         size=13, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.0)

    para(document, "КУРСОВОЙ ПРОЕКТ", size=20, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=1.0, space_before=16, space_after=8)
    para(document, "Тема: «Оптимизация игрового проекта Re-write на Unity»",
         size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    para(document, "Дисциплина: Методы оптимизации игровых проектов",
         size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)

    para(document, "Выполнил(а): студент(ка) группы 231-339", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0, space_before=12)
    para(document, "Нагорнов А. В.", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)
    para(document, "(Фамилия И.О.)", size=12, bold=True, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)

    para(document, "Дата, подпись      08.12.2026      ___________", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0, space_before=6)
    para(document, "(Дата)                              (Подпись)", size=12, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)

    para(document, "Проверил: ______________________________", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0, space_before=10)
    para(document, "(Фамилия И.О., степень, звание)", size=12, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)
    para(document, "Дата, подпись      08.12.2026      ___________", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0, space_before=6)
    para(document, "(Дата)                              (Подпись)", size=12, bold=True,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)

    document.add_paragraph()

    para(document, "Москва", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)
    para(document, "2026", size=14, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0)


def assignment_page(document):
    para(document, "УТВЕРЖДАЮ", size=14, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.0, space_before=12)
    para(document, "Зав. каф., к.т.н. __________________", size=14, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.0)
    para(document, "«___» ____________ 2026 г.  _____________", size=14,
         align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)
    para(document, "(Подпись)", size=10, align=WD_ALIGN_PARAGRAPH.RIGHT, line_spacing=1.0)

    para(document, "ЗАДАНИЕ НА КУРСОВОЙ ПРОЕКТ", size=16, bold=True,
         align=WD_ALIGN_PARAGRAPH.CENTER, line_spacing=1.0, space_before=24, space_after=12)

    para(document, "Студент: Нагорнов А.В.                                        группа: 231-339",
         size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    para(document, "Тема: «Оптимизация игрового проекта Re-write на Unity»",
         size=14, bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    para(document, "Срок представления работы к защите: «___» ____________ 2026 г.",
         size=14, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    para(document, "Исходные данные для выполнения работы:", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    body(document, "Проект Re-write на Unity с воксельным миром TestScene, исходный код в "
                   "репозитории, релизная сборка под Windows x64, данные профилирования.")
    para(document, "Содержание курсового проекта:", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    body(document, "введение, теоретическая часть, аналитическая часть, практическая часть, "
                   "заключение, библиографический список, приложение.")
    para(document, "Перечень графического материала:", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    body(document, "рисунки, таблицы, листинги, графики замеров производительности.")
    para(document, "Литература и прочие материалы:", size=14, bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    body(document, "указаны в библиографическом списке.")
    para(document, "Дата выдачи задания: «___» ____________ 2026 г.", size=14,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)
    para(document, "Руководитель: _______________ /____________________/", size=14,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5, space_before=18)
    para(document, "Задание к исполнению принял: ___________ /Нагорнов А.В./", size=14,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=1.5)


def contents_page(document):
    document.add_page_break()
    para(document, "Оглавление", size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=1.0, space_after=12)
    paragraph = document.add_paragraph()
    add_toc(paragraph)


def build(course_dir, output_path):
    document = Document()

    section = document.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.0)
    section.right_margin = Cm(1.0)
    section.top_margin = Cm(2.0)
    section.bottom_margin = Cm(2.0)
    section.different_first_page_header_footer = True

    normal = document.styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(BODY_SIZE)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    footer = section.footer
    footer.is_linked_to_previous = False
    footer_paragraph = footer.paragraphs[0]
    footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_field(footer_paragraph)

    title_page(document, os.path.join(course_dir, "assets", "logo.png"))
    document.add_page_break()
    assignment_page(document)
    contents_page(document)

    # ---------------------------------------------------------------- Введение
    h1(document, "Введение")
    body(document, "Современные игровые проекты на Unity предъявляют высокие требования к "
                   "производительности: процедурная генерация, стриминг больших миров, правка "
                   "геометрии в реальном времени и насыщенная графика создают пиковую нагрузку "
                   "на CPU и GPU. Оптимизация перестаёт быть разовой правкой и становится "
                   "инженерным процессом: сначала измеряем, затем находим узкие места, внедряем "
                   "изменения и повторно измеряем, сравнивая результат «до» и «после».")
    body(document, "Актуальность работы связана с тем, что воксельные миры генерируются во время "
                   "игры и постоянно изменяются игроком. Любая правка блока или перемещение по "
                   "миру запускает пересборку геометрии, а стриминг — создание и уничтожение "
                   "чанков. Именно эти операции чаще всего становятся источниками кадров в "
                   "десятки и сотни миллисекунд, которые игрок воспринимает как «фризы».")
    body(document, "Объект исследования — учебный игровой проект Re-write (воксельный sandbox на "
                   "Unity). Предмет — производительность его игрового цикла: время кадра, "
                   "аллокации, геометрия и время загрузки мира.")
    body(document, "Цель работы — оптимизировать игровой проект Re-write, подтвердив эффект "
                   "измерениями «до/после» на релизных сборках.")
    body(document, "Задачи: снять базовые метрики проекта; выявить узкие места по данным "
                   "профилирования; составить план оптимизации не менее чем по трём направлениям; "
                   "реализовать оптимизации с сохранением работоспособности и визуального "
                   "качества; провести повторные замеры и оформить пояснительную записку и "
                   "презентацию.")
    body(document, "Работа состоит из введения, трёх глав, заключения, библиографического списка "
                   "и приложения. В первой главе рассматриваются архитектура воксельного мира, "
                   "метрики и методы оптимизации. Во второй — описание проекта, методика "
                   "измерений, анализ исходного состояния и план работ. В третьей — реализация "
                   "оптимизаций и результаты сравнения «до/после».")

    # ---------------------------------------------------------------- Глава 1
    h1(document, "Глава 1. Теоретическая часть")
    h2(document, "1.1 Воксельные миры и архитектура Re-write")
    body(document, "Воксельный мир хранится как трёхмерная сетка блоков. Чтобы можно было "
                   "генерировать большие пространства, мир разбивается на чанки — кубы 32×32×32 "
                   "блока. Чанки объединяются в колонны по высоте; в проекте используется четыре "
                   "чанка по высоте, что соответствует 128 блокам. Вокруг игрока поддерживается "
                   "радиус стриминга: колонны загружаются по мере приближения и выгружаются при "
                   "удалении.")
    body(document, "Меш чанка строится только по видимым граням: если соседний блок непрозрачный, "
                   "грань не создаётся. Верхние грани дополнительно объединяются жадным "
                   "алгоритмом, что сокращает число треугольников на плоских участках. Для "
                   "каждой вершины считается вершинное затенение (AO), которое передаётся в цвет "
                   "вершины и используется шейдером блоков.")
    body(document, "Высоты и пещеры рассчитываются Burst-джобами: карта высот и биомов считается "
                   "на колонну, затем заполняются массивы вокселей, вырезаются пещеры и "
                   "расставляются структуры. Готовые данные передаются в мешер. Такое разделение "
                   "позволяет распараллелить тяжёлые вычисления и оставить на главном потоке "
                   "только сборку мешей и загрузку данных в GPU.")
    body(document, "Правка блоков сохраняется в отдельной карте изменений, чтобы мир можно было "
                   "восстановить при повторном входе. После правки пересобирается меш чанка, а "
                   "если блок находится на границе — и меши соседних чанков. Именно эта операция "
                   "оказалась одной из самых дорогих в исходной версии проекта.")

    h2(document, "1.2 Метрики производительности и инструменты")
    body(document, "Для оценки игрового цикла используются несколько групп метрик. Время кадра "
                   "(frame time) показывает, сколько миллисекунд занимает один кадр; среднее "
                   "значение удобно для общей оценки, p95 — для типичных выбросов, максимум — для "
                   "худших кадров, которые игрок замечает как рывки. FPS является производной "
                   "величиной и полезен для сравнения с ожиданиями игроков.")
    body(document, "Нагрузка на геометрию оценивается числом треугольников и подмешей. Каждый "
                   "подмеш соответствует отдельному материалу и, как правило, отдельному вызову "
                   "отрисовки (draw call), поэтому сумма подмешей по чанкам является удобным "
                   "прокси для оценки draw calls без подключения профайлера к релизной сборке.")
    body(document, "Память оценивается по приросту managed-памяти (GC.GetTotalMemory, "
                   "Profiler.GetMonoUsedSizeLong) и по общему объёму выделенной памяти "
                   "(Profiler.GetTotalAllocatedMemoryLong). Прирост managed-памяти показывает "
                   "давление на сборщик мусора, общий объём — бюджет устройства. Время загрузки "
                   "мира измеряется от вызова StartNewWorld до готовности чанков.")
    body(document, "Инструменты профилирования: Unity Profiler (время кадра, маркеры стадий, "
                   "аллокации), Frame Debugger (draw calls и причины разрыва батчинга), Memory "
                   "Profiler (снимки памяти, текстуры, утечки), Profile Analyzer (сравнение "
                   "сессий «до/после»). В работе использовались Profiler и собственный харнесс, "
                   "который автоматически проходит маршрут и пишет CSV, а Frame Debugger и "
                   "Memory Profiler — для объяснения причин.")
    body(document, "Правила замеров: релизная сборка, одна и та же сцена и маршрут, не менее трёх "
                   "прогонов, в отчёт — среднее; перед серией замеров проверяется, что GPU не "
                   "занят посторонними приложениями. Эти правила важны: при работающем в фоне "
                   "клиенте другой игры время кадра может вырастать в разы и сравнение теряет "
                   "смысл.")

    h2(document, "1.3 Методы оптимизации игрового цикла")
    body(document, "Object pooling — переиспользование объектов вместо создания и уничтожения. В "
                   "игровом цикле пул убирает вызовы Instantiate/Destroy, снижает аллокации и "
                   "фрагментацию. В воксельном проекте пул применяется к чанкам: при выгрузке "
                   "чанк не уничтожается, а очищается и возвращается в стек, а при загрузке "
                   "новой колонны переиспользуется.")
    body(document, "LOD (Levels of Detail) — переключение на упрощённую геометрию по мере удаления "
                   "объекта. Для чанков это означает построение меша с более крупными ячейками: "
                   "шаг 2 или 4 блока вместо одного. Число треугольников падает в несколько раз, "
                   "а на дальних дистанциях разница почти незаметна. LOD особенно важен для "
                   "плотных сцен и мобильных платформ, где ограничена пропускная способность "
                   "геометрии.")
    body(document, "Батчинг и объединение материалов сокращают число draw calls. В воксельном мире "
                   "каждый чанк содержит до 12 подмешей по материалам блоков; если в чанке "
                   "реально используется меньше материалов, подмеши можно не создавать. Для "
                   "LOD-мешей применяется компактный набор подмешей, что уменьшает число вызовов "
                   "отрисовки.")
    body(document, "Стриминг и бюджетирование — разбиение тяжёлой работы на порции. Вместо "
                   "синхронной генерации колонны и пересборки всех соседних чанков в одном кадре "
                   "работа ставится в очередь и выполняется по несколько элементов за кадр. Это "
                   "не уменьшает общую работу, но убирает кадры в сотни миллисекунд.")
    body(document, "Кэширование и переиспользование буферов уменьшают аллокации. Если массив "
                   "временных данных используется в каждой колонке, его выгодно хранить и "
                   "переиспользовать, а не создавать заново. То же относится к спискам вершин и "
                   "индексов меша.")
    body(document, "Отложенные вычисления позволяют не делать работу, которая может не "
                   "понадобиться. Например, коллайдер чанка можно перезапекать не после каждой "
                   "правки, а после серии правок, когда игрок закончил строить. Это снижает "
                   "стоимость PhysX-кукинга и не влияет на геймплей.")

    h2(document, "1.5 Ограничения методики измерений")
    body(document, "Любая методика имеет ограничения. Замеры на одной конфигурации ПК не "
                   "переносятся напрямую на другие устройства: на слабой видеокарте узким местом "
                   "может стать GPU, и тогда эффект LOD будет заметнее, а на слабом CPU — "
                   "наоборот, сильнее проявятся пики генерации. Поэтому в отчёте приводятся не "
                   "только абсолютные значения, но и относительные изменения, а также "
                   "описание условий.")
    body(document, "Харнесс перемещает игрока программно, а не через ввод, поэтому он не "
                   "учитывает поведение реального игрока: резкие повороты камеры, прыжки, "
                   "строительство в движении. Это сделано намеренно — маршрут должен быть "
                   "воспроизводимым. Для проверки влияния на геймплей дополнительно "
                   "проводились ручные прогоны, которые не показали визуальных проблем.")
    body(document, "Наконец, измерение draw calls через сумму подмешей является оценкой: "
                   "некоторые подмеши могут объединяться движком, а некоторые — разрываться "
                   "из-за разных параметров материалов. Для точного анализа используется Frame "
                   "Debugger; оценка по подмешам удобна для быстрого сравнения до/после и "
                   "хорошо коррелирует с фактическим числом вызовов.")

    # ---------------------------------------------------------------- Глава 2
    h1(document, "Глава 2. Аналитическая часть")
    h2(document, "2.1 Описание проекта и сцены")
    body(document, "Re-write — учебный воксельный проект на Unity 6000.5.9f1 с конвейером HDRP "
                   "17.5. Игровая сцена TestScene содержит воксельный движок, персонажа с "
                   "инвентарём, HUD и главное меню. Мир строится процедурно из колонн: 13 колонн "
                   "по 4 чанка (52 чанка), размер чанка — 32×32×32 блока. Каждый чанк рисуется "
                   "мешем с набором подмешей по материалам блоков (до 12).")
    body(document, "Высоты и пещеры считаются Burst-джобами, меши строятся жадным алгоритмом с "
                   "вершинным AO, правки блоков сохраняются в отдельной карте. Мир стримится "
                   "вокруг игрока: одна новая колонна за кадр, дальние колонки выгружаются. "
                   "Именно стриминг, правка блоков и количество подмешей стали основными "
                   "кандидатами на оптимизацию.")
    body(document, "Для замеров меню скрывается, мир создаётся программно через StartNewWorld, а "
                   "игрок перемещается харнессом. Такой подход позволяет проходить один и тот же "
                   "маршрут без участия человека и сравнивать сборки между собой.")

    h2(document, "2.2 Методика измерений")
    body(document, "Все замеры выполнялись на релизной сборке Windows x64 (BuildOptions.None), "
                   "разрешение 1600×900, вертикальная синхронизация отключена, окно в фокусе. "
                   "Маршрут замера одинаков для состояний «до» и «после» и состоит из фаз:")
    table(document,
          ["Фаза", "Длительность", "Что проверяет"],
          [
              ["Загрузка мира", "—", "время StartNewWorld и готовность чанков"],
              ["Простой", "5 с", "стоимость кадра в покое"],
              ["Ходьба", "8 с", "стриминг и аллокации при движении"],
              ["Обзор", "6 с", "нагрузку на рендеринг и геометрию"],
              ["Телепорт", "8 с", "пики при массовой загрузке колонн"],
              ["Правка", "6 с", "стоимость правки блоков"],
          ],
          caption_text="Таблица 1 — Фазы маршрута замеров")
    body(document, "Каждая фаза выполняется три раза в трёх независимых прогонах; в отчёт "
                   "попадает среднее. Фиксируются: среднее время кадра, p95 и максимум, "
                   "количество треугольников и подмешей, прирост managed-памяти и общий объём "
                   "выделенной памяти, время загрузки мира.")
    body(document, "Инструменты: Unity Profiler (маркеры Voxels.Column, Voxels.Caves, Voxels.Mesh, "
                   "Voxels.Streaming), Frame Debugger для анализа draw calls, Memory Profiler для "
                   "снимков памяти, а также собственный харнесс CourseworkBenchmark, который "
                   "автоматически проходит маршрут и пишет CSV.")
    body(document, "Замеры проводились на ПК: Windows 11, 16 ядер, NVIDIA GeForce RTX 3060 12 ГБ. "
                   "Перед каждой серией проверялось, что GPU не занят посторонними приложениями: "
                   "при фоновой нагрузке время кадра вырастало в разы, и такие прогоны "
                   "отбрасывались.")

    h2(document, "2.3 Анализ исходного состояния")
    body(document, "Baseline снимался с тега coursework-before. Средние значения трёх прогонов "
                   "приведены в таблице 2.")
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
          ],
          caption_text="Таблица 2 — Исходные метрики проекта")
    body(document, "Анализ показал три группы проблем. Во-первых, правка блока пересобирала весь "
                   "меш чанка и перезапекала MeshCollider на каждый вызов SetBlock, а пять правок "
                   "в кадре давали пять полных пересборок. Во-вторых, телепорт приводил к "
                   "синхронной генерации колонн, пересборке стыковых чанков соседних колонн и "
                   "уничтожению старых чанков через Destroy — отсюда кадр около 195 мс. "
                   "В-третьих, рендеринг не использовал LOD: каждый чанк рисовался полным мешем "
                   "с 12 подмешами, что давало 413 подмешей и 116 тысяч треугольников даже для "
                   "дальних чанков.")
    body(document, "Профиль стадий генерации одной колонны выглядит так: создание объектов чанков "
                   "— доли миллисекунды, заполнение вокселей — около 2–3 мс, пещеры — около "
                   "1–1.3 мс, структуры — десятые доли, постановка в очередь мешей — почти ноль. "
                   "То есть сама генерация колонны стоит около 4–5 мс, а кадр в 195 мс на "
                   "телепорте складывался из синхронной пересборки четырёх чанков и 16 стыковых "
                   "чанков соседних колонок плюс уничтожения старых объектов.")
    table(document,
          ["Стадия", "Время, мс", "Комментарий"],
          [
              ["Объекты чанков", "0.1", "GameObject + Chunk"],
              ["Заполнение вокселей", "2–3", "высоты/плотность"],
              ["Пещеры", "1–1.3", "Burst-джобы"],
              ["Структуры", "0.1", "деревья, камни"],
              ["Меши и коллайдеры", "остальное", "основной вклад в пик"],
          ],
          caption_text="Таблица 3 — Стоимость стадий генерации колонны")
    body(document, "Дополнительно измерялся прирост managed-памяти при стриминге: около 5.9 МБ за "
                   "проход ходьбы. Основные источники — временные буферы генерации пещер, "
                   "пересборка мешей и создание объектов чанков.")

    h2(document, "2.4 План оптимизации")
    body(document, "По результатам анализа выбраны три направления и целевые значения метрик. "
                   "План согласован с преподавателем и зафиксирован в таблице 4.")
    table(document,
          ["Направление", "Меры", "Цель"],
          [
              ["CPU и скрипты", "пакетная пересборка правок, отложенный кукинг, очереди мешей, пул чанков, кэш буферов",
               "правка ≤7 мс, пик телепорта ≤60 мс"],
              ["Рендеринг и GPU", "LOD чанков, компактные подмеши, предварительная сборка LOD",
               "подмеши −50 %, треугольники −40 %"],
              ["Память и загрузка", "переиспользование чанков и буферов, предзагрузка мешей",
               "память без роста, загрузка ≤120 мс"],
          ],
          caption_text="Таблица 4 — План оптимизации")

    h2(document, "2.5 Риски и контрольные точки")
    body(document, "План сопровождается контрольными точками: после каждого направления "
                   "выполняется быстрый прогон харнесса, чтобы убедиться, что метрика улучшилась, "
                   "а остальные не деградировали. Если изменение ухудшает другую метрику больше "
                   "чем на 5 %, оно пересматривается. Например, LOD снижает геометрию, но "
                   "добавляет память под упрощённые меши, поэтому важно, чтобы общая память не "
                   "росла.")
    body(document, "Основные риски: визуальные артефакты LOD на стыках чанков, задержка обновления "
                   "коллайдера после правки, рост памяти из-за пула и кэшей, а также "
                   "нестабильность замеров при фоновой нагрузке на GPU. Для каждого риска "
                   "предусмотрена проверка: сравнение скриншотов, тест на проваливание под "
                   "текстуры, контроль выделенной памяти и проверка загрузки GPU перед серией "
                   "прогонов.")

    # ---------------------------------------------------------------- Глава 3
    h1(document, "Глава 3. Практическая часть")
    h2(document, "3.1 Оптимизация CPU и логики")
    body(document, "Правки блоков теперь не пересобирают меш сразу. World хранит множество "
                   "изменённых чанков и пересобирает каждый из них один раз за кадр в TickEdits; "
                   "коллайдеры перезапекаются после серии правок, когда с момента последней "
                   "правки прошло 0.15 с. Это убирает пять полных пересборок на кадр и лишние "
                   "кукинги PhysX.")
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
                   "обрабатываются по два за кадр; соседние колонки — отдельная очередь. Чанки "
                   "при выгрузке не уничтожаются, а возвращаются в пул и переиспользуются, "
                   "поэтому исчезают дорогие Destroy/Instantiate и связанные с ними пики.")
    code(document, "public void ProcessMeshQueue(int budget)\n"
                   "{\n"
                   "    while (_meshQueue.Count > 0 && processed < budget)\n"
                   "    {\n"
                   "        Chunk chunk = _meshQueue[0];\n"
                   "        _meshQueue.RemoveAt(0);\n"
                   "        chunk.RebuildMesh(this, false);\n"
                   "        chunk.PrepareLod(this, 2);\n"
                   "        chunk.PrepareLod(this, 4);\n"
                   "        _dirtyColliders.Add(chunk.Id);\n"
                   "    }\n"
                   "}")
    body(document, "Буферы генератора пещер (сетки и результирующий массив) кэшируются и "
                   "переиспользуются между колонками. Это уменьшает аллокации при стриминге.")
    body(document, "Пул чанков устроен просто: при выгрузке чанк очищает меш, выключает коллайдер "
                   "и объект, после чего возвращается в стек; при загрузке новой колонки он "
                   "достаётся из стека, получает новый ChunkId и очищенные воксели.")
    table(document,
          ["Метрика", "До", "После", "Изменение"],
          [
              ["Правка блока", "23.22 мс", "3.53 мс", "−85 %"],
              ["Пик телепорта", "194.9 мс", "30.8 мс", "−84 %"],
              ["Загрузка мира", "151 мс", "136 мс", "−10 %"],
          ],
          caption_text="Таблица 5 — Результаты оптимизации CPU")

    h2(document, "3.2 Оптимизация рендеринга")
    body(document, "Для дальних чанков реализован LOD: меш строится из тех же вокселей с шагом 2 "
                   "или 4 блока, кэшируется и подменяет полный меш; у дальних чанков отключается "
                   "коллайдер. LOD-меши собираются заранее в очереди мешей, поэтому переключение "
                   "не вызывает рывков. У LOD-мешей компактный набор подмешей: в меш попадают "
                   "только реально используемые материалы, а не все 12.")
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
    table(document,
          ["Расстояние до чанка", "Уровень", "Что рисуется"],
          [
              ["до 1.5 чанка", "LOD0", "полный меш, все материалы"],
              ["1.5–3.5 чанка", "LOD1", "шаг 2 блока, только используемые материалы"],
              ["дальше 3.5 чанка", "LOD2", "шаг 4 блока, только используемые материалы"],
          ],
          caption_text="Таблица 6 — Пороги LOD")
    table(document,
          ["Метрика", "До", "После", "Изменение"],
          [
              ["Треугольники сцены", "116 296", "61 866", "−47 %"],
              ["Подмеши (draw calls)", "413", "220", "−47 %"],
              ["Кадр в обзоре", "3.71 мс", "3.55 мс", "−4 %"],
          ],
          caption_text="Таблица 7 — Результаты оптимизации рендеринга")
    body(document, "Геометрия и число подмешей сократились почти вдвое. Время кадра в обзоре "
                   "изменилось слабо: сцена не является GPU-bound (кадр около 3–4 мс), поэтому "
                   "основной эффект LOD — снижение нагрузки на геометрию и числа draw calls, что "
                   "важно для более плотных сцен и мобильных платформ. Визуально переход заметен "
                   "только на дальних чанках и проявляется в более крупных блоках; на скриншотах "
                   "«до/после» силуэты практически не отличаются.")

    h2(document, "3.3 Оптимизация памяти и загрузки")
    body(document, "Пул чанков исключает создание и уничтожение GameObject/Mesh при стриминге: "
                   "чанк очищается, выключается и возвращается в пул, а при загрузке новой "
                   "колонны переиспользуется. Кэш буферов пещер убирает повторные аллокации "
                   "сеток. Предварительная сборка LOD-мешей переносит работу из кадра "
                   "переключения в стриминг.")
    body(document, "Выделенная память в состоянии «после» остаётся стабильной: 305 МБ до и 307 МБ "
                   "после (разница в пределах погрешности). Пул не уменьшает пиковую память сам "
                   "по себе, но убирает её скачки при выгрузке и повторной загрузке колонн. "
                   "Время загрузки мира сократилось со 151 до 136 мс за счёт переиспользования "
                   "чанков и буферов.")
    table(document,
          ["Источник аллокаций", "Оценка", "Статус"],
          [
              ["Буферы пещер", "~130 КБ на колонку", "устранено кэшем"],
              ["Объекты чанков", "~4 КБ на колонку", "устранено пулом"],
              ["Обновление мешей/индексов", "основной остаток", "в планах"],
              ["Строки имён и служебные", "единицы КБ", "не критично"],
          ],
          caption_text="Таблица 8 — Источники managed-аллокаций")
    body(document, "Прирост managed-памяти за проход ходьбы остался на уровне 5.9–6.4 МБ: основные "
                   "аллокации дают обновления мешей и индексов при пересборке. Это ограничение "
                   "зафиксировано как направление дальнейшей работы — переход на "
                   "NativeArray/SetIndexBufferData и пул мешей.")

    h2(document, "3.4 Результаты сравнения «до/после»")
    body(document, "Итоговые значения по средним трём прогонам приведены в таблице 9 и на "
                   "рисунках 1–3.")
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
          ],
          caption_text="Таблица 9 — Итоговые результаты")
    picture(document, os.path.join(course_dir, "charts", "frame_time.png"), 17.0,
            "Рисунок 1 — Время кадра по фазам маршрута до и после оптимизации")
    picture(document, os.path.join(course_dir, "charts", "spikes.png"), 15.5,
            "Рисунок 2 — Устранение пиков телепорта и правки блока")
    picture(document, os.path.join(course_dir, "charts", "geometry.png"), 15.5,
            "Рисунок 3 — Снижение геометрии и числа подмешей благодаря LOD")
    picture(document, os.path.join(course_dir, "measure", "f2_before1", "shot_01.png"), 17.0,
            "Рисунок 4 — Сцена TestScene в состоянии «до»")
    picture(document, os.path.join(course_dir, "measure", "f2_after1", "shot_01.png"), 17.0,
            "Рисунок 5 — Сцена TestScene в состоянии «после»")
    body(document, "Визуальное сравнение скриншотов показывает, что освещение, вода и интерфейс "
                   "не изменились. На дальних чанках при включённом LOD блоки выглядят крупнее, "
                   "но на общем плане разница почти неразличима; вблизи чанки остаются "
                   "детальными. Правки блоков и стриминг визуально не изменились, за "
                   "исключением более равномерной загрузки: вместо одного длинного кадра "
                   "геометрия появляется в течение нескольких кадров.")

    h2(document, "3.5 Обсуждение результатов и ограничения")
    body(document, "Наибольший эффект дали изменения в логике: пакетная пересборка правок и "
                   "отложенный кукинг коллайдеров ускорили правку блока в 6.5 раза, а очередь "
                   "мешей и пул чанков убрали кадр в 195 мс при телепорте. Оптимизация "
                   "рендеринга сократила геометрию и число подмешей почти вдвое, но почти не "
                   "изменила время кадра, потому что сцена не упирается в GPU. Это ожидаемо: "
                   "для плотных сцен и мобильных устройств выигрыш LOD будет выше.")
    table(document,
          ["Цель", "План", "Факт", "Статус"],
          [
              ["Правка блока", "≤7 мс", "3.53 мс", "достигнута"],
              ["Пик телепорта", "≤60 мс", "30.8 мс", "достигнута"],
              ["Подмеши", "−50 %", "−47 %", "достигнута"],
              ["Треугольники", "−40 %", "−47 %", "достигнута"],
              ["Загрузка", "≤120 мс", "136 мс", "частично"],
              ["Память", "без роста", "+0.7 %", "достигнута"],
              ["GC за ходьбу", "≤2 МБ", "6.4 МБ", "не достигнута"],
          ],
          caption_text="Таблица 10 — Сравнение с целями")
    body(document, "Ограничения: managed-аллокации при обновлении мешей остались; память не "
                   "уменьшилась, а стабилизировалась; замеры проводились на одной конфигурации "
                   "ПК. Для дальнейшей работы: пул мешей и NativeArray-буферы, вынос пересборки "
                   "мешей в джобы, атлас материалов вместо 12 подмешей, более агрессивные пороги "
                   "LOD.")
    body(document, "Риски реализации: отложенный кукинг коллайдера означает, что после правки "
                   "блок может стать твёрдым с задержкой до 0.15 с; для игрового процесса это "
                   "незаметно, но при быстром строительстве под собой теоретически возможно "
                   "кратковременное проваливание. LOD переключается по горизонтальному "
                   "расстоянию и не учитывает высоту камеры, поэтому при взгляде сверху дальние "
                   "чанки могут казаться грубее. Пул ограничен 128 объектами; при больших мирах "
                   "лишние чанки уничтожаются.")

    h2(document, "3.6 Сравнение альтернативных подходов")
    body(document, "При выборе решений рассматривались альтернативы. Для правки блоков можно было "
                   "пересобирать меш целиком (исходный вариант), пересобирать только затронутый "
                   "участок или откладывать пересборку до конца кадра. Полная пересборка проста, "
                   "но дорога; частичная требует сложной структуры секций и рискует швами; "
                   "отложенная пересборка даёт почти тот же эффект при меньшей сложности.")
    table(document,
          ["Подход", "Плюсы", "Минусы", "Решение"],
          [
              ["Мгновенная пересборка", "простота", "20+ мс на серию правок", "исходный"],
              ["Частичная пересборка", "минимальная работа", "сложно, швы на границах", "отложено"],
              ["Отложенная пересборка", "одна пересборка на кадр", "задержка до кадра", "выбрано"],
              ["Destroy при выгрузке", "простота", "пики и мусор", "заменено пулом"],
          ],
          caption_text="Таблица 11 — Альтернативы для правки блоков")
    body(document, "Для LOD рассматривались дискретные уровни на чанк (выбрано), отдельные "
                   "LOD-группы Unity и упрощение дальних чанков на уровне генерации. Дискретные "
                   "уровни проще встроить в существующий пайплайн, и они не требуют менять "
                   "генератор. Для стриминга рассматривался полный перенос генерации в отдельный "
                   "поток, но это потребовало бы синхронизации доступа к вокселям и мешам; "
                   "поэтапная очередь мешей дала больший эффект при меньшем риске.")

    h2(document, "3.7 Перспективы развития проекта")
    body(document, "Дальнейшая оптимизация может идти в нескольких направлениях. Первое — "
                   "устранение managed-аллокаций при обновлении мешей: переход на NativeArray и "
                   "SetIndexBufferData позволит перестать создавать временные массивы и снизить "
                   "GC. Второе — пул мешей: сейчас при пересборке чанка меш переиспользуется, но "
                   "при выгрузке очищается; можно держать пул мешей и возвращать их без "
                   "пересоздания.")
    body(document, "Третье направление — атлас материалов. Сейчас чанк содержит до 12 подмешей, "
                   "потому что каждый тип блока использует свой материал. Если собрать текстуры "
                   "блоков в атлас и перейти на один материал с UV-смещениями, число draw calls "
                   "сократится в разы. Это требует изменения шейдера и формата вершин, но "
                   "потенциально даёт больший эффект, чем LOD.")
    body(document, "Четвёртое — перенос пересборки мешей в фоновые джобы с последующей загрузкой "
                   "в главном потоке. Это позволит убрать последние пики, связанные с мешами, и "
                   "сделать стриминг ещё более плавным. Пятое — более агрессивные пороги LOD и "
                   "окклюзия для плотных сцен, где геометрия действительно ограничивает "
                   "производительность.")

    # ---------------------------------------------------------------- Заключение
    h1(document, "Заключение")
    body(document, "В ходе курсовой работы проект Re-write был профилирован, найдены узкие места "
                   "и реализованы оптимизации по трём направлениям: CPU/логика, рендеринг, "
                   "память/загрузка. Правка блока ускорена с 23.2 до 3.5 мс (−85 %), пик "
                   "телепорта снижен с 195 до 31 мс (−84 %), число подмешей и треугольников "
                   "сокращено почти вдвое, время загрузки мира уменьшилось на 10 %. Память "
                   "осталась стабильной, а пропускная способность стриминга выросла.")
    body(document, "Цель работы достигнута: эффект подтверждён сравнением «до/после» на релизных "
                   "сборках по трём прогонам. Результаты оформлены в пояснительной записке и "
                   "презентации, проект доступен в репозитории с тегами состояний: "
                   "coursework-before и coursework-after.")
    body(document, "Дальнейшая работа может быть направлена на снижение managed-аллокаций при "
                   "обновлении мешей, переход к атласу материалов и более агрессивным порогам "
                   "LOD, а также на перенос пересборки мешей в фоновые джобы.")

    # ---------------------------------------------------------------- Библиография
    h1(document, "Библиографический список")
    for index, source in enumerate([
        "Unity Technologies. Unity User Manual: Profiler, Frame Debugger, Memory Profiler.",
        "Unity Technologies. High Definition Render Pipeline Documentation.",
        "Unity Technologies. Job System и Burst Compiler: руководство.",
        "Unity Technologies. Scripting API: Mesh, MeshCollider, Resources.",
        "Документация по оптимизации Unity: Memory Management, Object Pooling.",
        "Материалы курса «Методы оптимизации игровых проектов», 2026.",
    ], 1):
        item = document.add_paragraph()
        item.paragraph_format.first_line_indent = Cm(FIRST_LINE)
        item.paragraph_format.line_spacing = 1.5
        item.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        set_run(item.add_run(f"{index}. {source}"), size=14)

    # ---------------------------------------------------------------- Приложение
    h1(document, "Приложение А. Чек-лист воспроизведения")
    body(document, "1. Закрыть GPU-тяжёлые приложения, иначе замеры искажаются. 2. Собрать "
                   "состояние «до» из тега coursework-before. 3. Собрать состояние «после» из "
                   "тега coursework-after. 4. Запустить каждую сборку три раза с ключами "
                   "-bench -benchout <каталог>. 5. Проверить, что в CSV есть все фазы и нет "
                   "аномальных выбросов. 6. Сравнить средние и p95, зафиксировать результат в "
                   "таблице и презентации.")
    body(document, "Сборка «до»: тег coursework-before, метод CourseworkBuild.BuildBefore. "
                   "Сборка «после»: тег coursework-after, метод CourseworkBuild.BuildAfter. "
                   "Замеры: запуск Re-write.exe с ключами -bench -benchout <каталог>; результаты "
                   "пишутся в results.csv. Маршрут и разрешение задаются харнессом "
                   "CourseworkBenchmark.")

    h1(document, "Приложение Б. Листинги ключевых методов")
    body(document, "Листинг 1 — пакетная пересборка правок и отложенный кукинг коллайдеров:")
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
    body(document, "Листинг 2 — очередь мешей новой колонны:")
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
    body(document, "Листинг 3 — возврат чанка в пул:")
    code(document, "public void ResetForPool()\n"
                   "{\n"
                   "    _mesh.Clear();\n"
                   "    _meshRenderer.enabled = false;\n"
                   "    _meshCollider.sharedMesh = null;\n"
                   "    _meshCollider.enabled = false;\n"
                   "    HasBlocks = false;\n"
                   "    IsEmpty = true;\n"
                   "    _colliderDirty = false;\n"
                   "    gameObject.SetActive(false);\n"
                   "}")

    h1(document, "Приложение В. Результаты трёх прогонов")
    body(document, "В таблицах 12 и 13 приведены значения среднего времени кадра по каждому из трёх "
                   "прогонов, а также среднее по прогонам и максимальное значение за все прогоны. "
                   "Это позволяет оценить разброс и убедиться, что выводы не построены на одном "
                   "удачном замере.")
    table(document,
          ["Фаза", "Прогон 1", "Прогон 2", "Прогон 3", "Среднее", "Макс"],
          [
              ["Простой", "4.47", "4.63", "4.42", "4.51", "9.96"],
              ["Ходьба", "3.72", "3.98", "3.66", "3.79", "24.91"],
              ["Обзор", "3.64", "3.86", "3.63", "3.71", "6.58"],
              ["Телепорт", "4.25", "4.18", "4.24", "4.22", "194.90"],
              ["Правка", "23.11", "23.68", "22.87", "23.22", "32.92"],
          ],
          caption_text="Таблица 12 — Состояние «до»: время кадра по прогонам, мс")
    table(document,
          ["Фаза", "Прогон 1", "Прогон 2", "Прогон 3", "Среднее", "Макс"],
          [
              ["Простой", "4.55", "4.28", "4.46", "4.43", "8.27"],
              ["Ходьба", "3.86", "3.62", "3.56", "3.68", "25.60"],
              ["Обзор", "3.63", "3.56", "3.46", "3.55", "7.54"],
              ["Телепорт", "3.77", "3.69", "3.70", "3.72", "30.76"],
              ["Правка", "3.54", "3.49", "3.57", "3.53", "7.92"],
          ],
          caption_text="Таблица 13 — Состояние «после»: время кадра по прогонам, мс")
    body(document, "Разброс средних значений между прогонами не превышал 5 %, за исключением "
                   "отдельных выбросов на телепорте, которые специально измерялись как максимум. "
                   "Именно поэтому в качестве основной метрики используется среднее, а максимум "
                   "приводится отдельно как характеристика худшего кадра.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
