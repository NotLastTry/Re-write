#!/usr/bin/env python3
"""Отчёт по ЛР №2 (архитектура и проектирование под оптимизацию).

Запуск:
    python build_report.py <каталог_lab2> <выходной_docx>

Оформление — как в ЛР №1: титульный лист, цель, задание, разделы 2–5, вывод,
несколько скриншотов прототипа и фрагменты кода.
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


def add_picture(document, path, width_cm=15.5):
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
    para(document, "ЛАБОРАТОРНАЯ РАБОТА № 2", bold=True, size=18, align=WD_ALIGN_PARAGRAPH.CENTER,
         line_spacing=spacing)
    document.add_paragraph()
    para(document, "Дисциплина: Методы оптимизации игровых проектов", bold=True,
         align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)
    para(document, "Тема: Архитектурные основы и проектирование под оптимизацию в игровых проектах",
         bold=True, align=WD_ALIGN_PARAGRAPH.LEFT, line_spacing=spacing)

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


def build(lab_dir, output_path):
    document = Document()
    style_document(document)
    title_page(document, os.path.join(lab_dir, "assets", "logo.png"))
    document.add_page_break()

    mixed(document, [
        ("Цель: ", True),
        ("ознакомление с базовыми принципами архитектуры игровых движков, паттернами проектирования, "
         "а также применением многопоточности, асинхронности, кэширования и lazy loading для повышения "
         "производительности игровых приложений.", False),
    ])
    mixed(document, [
        ("Задание: ", True),
        ("спроектировать и реализовать простой прототип игры с двумя и более паттернами проектирования, "
         "асинхронной загрузкой ресурсов, кэшированием часто используемых данных и ленивой загрузкой "
         "второстепенных ассетов; описать структуру прототипа, применённые паттерны, фрагменты кода "
         "и влияние решений на производительность и масштабируемость.", False),
    ])

    document.add_paragraph()
    para(document, "Выполнение работы", align=WD_ALIGN_PARAGRAPH.CENTER)

    # ---------------------------------------------------------------- 2
    heading(document, "2. Паттерны проектирования")
    body(document, "Прототип — мини-аркада: игрок на арене стреляет по движущимся целям, за попадания "
                   "начисляются очки, за пропущенные цели снимаются жизни. В основе архитектуры четыре "
                   "паттерна, каждый из которых влияет на производительность или на стоимость поддержки.")

    heading(document, "2.1. Singleton — единое состояние игры")
    body(document, "GameManager — единственная точка состояния (счёт, жизни, конец игры) и доступа к нему. "
                   "HUD и игровой цикл не ищут его по сцене и не хранят ссылки: они обращаются к "
                   "GameManager.Instance. Цена паттерна — глобальная зависимость и сложность "
                   "юнит-тестирования, поэтому Singleton оставлен только для состояния сессии, "
                   "а поведение вынесено в компоненты.")
    code(document, "public static GameManager Instance { get; private set; }\n"
                   "\n"
                   "void Awake()\n"
                   "{\n"
                   "    if (Instance != null && Instance != this) { Destroy(gameObject); return; }\n"
                   "    Instance = this;\n"
                   "}")

    heading(document, "2.2. Object Pool — пул объектов")
    body(document, "Пул — ключевой паттерн для горячего цикла. Пули, цели и эффекты попадания не создаются "
                   "и не уничтожаются, а берутся из пула и возвращаются в него. Интерфейс IPoolable "
                   "сбрасывает состояние объекта при выдаче, пул прогревается заранее (32 пули, 16 целей), "
                   "поэтому в бою нет ни Instantiate, ни Destroy, ни мусора для сборщика мусора.")
    code(document, "public T Get(Vector3 position, Quaternion rotation)\n"
                   "{\n"
                   "    T item = _free.Count > 0 ? _free.Pop() : Create();\n"
                   "    item.transform.SetPositionAndRotation(position, rotation);\n"
                   "    item.gameObject.SetActive(true);\n"
                   "    _active.Add(item);\n"
                   "    (item as IPoolable)?.OnSpawned();\n"
                   "    return item;\n"
                   "}\n"
                   "\n"
                   "public void Release(T item)\n"
                   "{\n"
                   "    if (item == null || !_active.Remove(item)) return;\n"
                   "    (item as IPoolable)?.OnDespawned();\n"
                   "    item.gameObject.SetActive(false);\n"
                   "    _free.Push(item);\n"
                   "}")

    heading(document, "2.3. Observer и событийная архитектура")
    body(document, "GameManager публикует события ScoreChanged, LivesChanged и GameOver, а HUD подписывается "
                   "на них. Интерфейс не опрашивает игру каждый кадр и не зависит от её внутренностей; "
                   "при добавлении звука или аналитики достаточно добавить ещё одного подписчика.")
    code(document, "public event Action<int> ScoreChanged;\n"
                   "\n"
                   "public void AddScore(int amount)\n"
                   "{\n"
                   "    if (IsGameOver) return;\n"
                   "    Score += amount;\n"
                   "    ScoreChanged?.Invoke(Score);\n"
                   "}")

    heading(document, "2.4. Component — композиция вместо наследования")
    body(document, "Игровые объекты собраны из компонентов с одной обязанностью: Bullet отвечает за полёт "
                   "и время жизни, Target — за движение к базе, PlayerControllerLab2 — за ввод и стрельбу, "
                   "HitEffect — за анимацию эффекта. Lab2Bootstrap только собирает сцену и связывает "
                   "компоненты, а не реализует их поведение. Композиция упрощает переиспользование "
                   "и изменение отдельных частей.")

    # ---------------------------------------------------------------- 3
    heading(document, "3. Асинхронность и многопоточность")
    heading(document, "3.1. Асинхронная загрузка ресурсов")
    body(document, "Префабы пули и цели загружаются через Resources.LoadAsync в корутине: кадр не "
                   "блокируется, прогресс загрузки доступен, игра стартует после её завершения. "
                   "Синхронный Resources.Load на это время заблокировал бы главный поток и дал бы "
                   "заметный рывок при старте.")
    code(document, "public IEnumerator LoadAsync<T>(string path, Action<T> onLoaded)\n"
                   "    where T : UnityEngine.Object\n"
                   "{\n"
                   "    if (_cache.TryGetValue(path, out var cached)) { CacheHits++; onLoaded(cached as T); yield break; }\n"
                   "\n"
                   "    var request = Resources.LoadAsync<T>(path);\n"
                   "    while (!request.isDone) { Progress = request.progress; yield return null; }\n"
                   "\n"
                   "    T asset = request.asset as T;\n"
                   "    _cache[path] = asset;\n"
                   "    onLoaded(asset);\n"
                   "}")

    heading(document, "3.2. Почему корутины, а не потоки")
    body(document, "API Unity (Transform, GameObject, материалы) можно вызывать только из главного потока, "
                   "поэтому в прототипе асинхронность применяется к загрузке и вводу-выводу, а тяжёлые "
                   "вычисления в проекте выносятся в Burst-джобы — так сделано в воксельном движке Re-write. "
                   "Отдельные потоки оправданы для чистой математики без обращения к Unity API, но требуют "
                   "синхронизации и осторожной передачи данных.")

    heading(document, "3.3. Какие задачи стоит распараллеливать")
    body(document, "Типичные кандидаты — загрузка ассетов и сцен, сетевые запросы, просчёт ИИ и поиска "
                   "пути, процедурная генерация. Рендер и физика уже используют собственные потоки, "
                   "и вмешиваться в них не нужно; главный поток стоит разгружать от всего, что можно "
                   "посчитать заранее или отложить.")

    # ---------------------------------------------------------------- 4
    heading(document, "4. Кэширование и lazy loading")
    heading(document, "4.1. Кэш ассетов")
    body(document, "AssetLoader хранит загруженные ассеты в словаре по пути: повторный запрос возвращает "
                   "объект из кэша (CacheHits) и не идёт на диск. Этот же механизм использует ленивая "
                   "загрузка — после первого обращения ассет доступен мгновенно.")

    heading(document, "4.2. Кэш результатов вычислений")
    body(document, "Поле шума 128×128 с четырьмя октавами считается один раз при первом обращении, "
                   "а затем только сэмплируется. В замере 100 000 сэмплов: 2.0 мс с кэшем против 16.2 мс "
                   "без него — в 8 раз быстрее; сама сборка поля занимает около трёх миллисекунд "
                   "и выполняется один раз.")
    code(document, "public float Sample(float x, float z)\n"
                   "{\n"
                   "    if (!_built) Build();                    // тяжёлое поле считается один раз\n"
                   "    int ix = Mathf.Abs(Mathf.FloorToInt(x)) % Size;\n"
                   "    int iz = Mathf.Abs(Mathf.FloorToInt(z)) % Size;\n"
                   "    return _field[iz * Size + ix];\n"
                   "}")

    heading(document, "4.3. Lazy loading второстепенных ассетов")
    body(document, "Эффект попадания — второстепенный ассет: он грузится не на старте, а при первом "
                   "попадании. Если игрок ни разу не попал, время загрузки и память не тратятся. "
                   "После загрузки эффект тоже живёт в пуле.")
    code(document, "AssetLoader.Instance.GetLazy<GameObject>(\"HitEffect\", asset =>\n"
                   "{\n"
                   "    var prefab = asset.GetComponent<HitEffect>();\n"
                   "    EffectPool = new ObjectPool<HitEffect>(prefab, _poolRoot, 8);\n"
                   "    EffectPool.Get(position, Quaternion.identity);\n"
                   "});")

    heading(document, "4.4. Инвалидация кэша")
    body(document, "Кэш ассетов живёт до конца сцены. Кэш поля шума статичен, поэтому при изменении "
                   "параметров генерации его нужно пересобрать; в прототипе параметры фиксированы, "
                   "и пересборка не требуется. В общем случае кэш должен иметь явный ключ (параметры "
                   "вычисления) и правило сброса.")

    # ---------------------------------------------------------------- 5
    heading(document, "5. Прототип и его архитектура")
    body(document, "Прототип — мини-аркада Cube Shooter. Игрок перемещается по арене (WASD) и стреляет "
                   "(пробел или ЛКМ), цели едут к игроку, за попадание начисляется 10 очков, за "
                   "пропущенную цель снимается жизнь; после трёх промахов игра заканчивается и "
                   "перезапускается клавишей R.")
    body(document, "Структура прототипа:")
    body(document, "• Core: GameManager (Singleton и события), ObjectPool<T> и IPoolable, AssetLoader "
                   "(асинхронная загрузка и кэш), ComputeCache (кэш поля шума);")
    body(document, "• Gameplay: Bullet, Target, PlayerControllerLab2, HitEffect;")
    body(document, "• UI: Hud (подписка на события GameManager);")
    body(document, "• Lab2Bootstrap — сборка сцены кодом, пулы, игровой цикл; Lab2Benchmark — замер "
                   "стоимости пула и кэша.")
    body(document, "Поток кадра: ввод игрока → выстрел берёт пулю из пула → пули летят и проверяются "
                   "на попадание → при попадании цель и пуля возвращаются в пул, начисляются очки "
                   "(событие обновляет HUD), при первом попадании лениво загружается эффект. "
                   "Цель, дошедшая до базы, возвращается в пул и снимает жизнь. Ни один объект "
                   "не создаётся и не уничтожается в игровом цикле.")

    add_picture(document, os.path.join(lab_dir, "captures", "game_01.png"), 15.5)
    caption(document, "Рис. 1. Прототип при запуске: арена, игрок, цели, HUD со статистикой пула и кэша")

    add_picture(document, os.path.join(lab_dir, "captures", "game_02.png"), 15.5)
    caption(document, "Рис. 2. Игровой процесс: пули из пула, попадания и счёт")

    add_picture(document, os.path.join(lab_dir, "captures", "game_03.png"), 15.5)
    caption(document, "Рис. 3. Лениво загруженный эффект попадания (синяя сфера) в работе")

    body(document, "Замер на прототипе: создание 2000 объектов через Instantiate/Destroy занимает 17.0 мс, "
                   "через пул — 2.9 мс (в 5.8 раза быстрее); 100 000 сэмплов поля шума — 2.0 мс с кэшем "
                   "против 16.2 мс без кэша (в 8.1 раза). Асинхронная загрузка префабов не блокирует "
                   "кадр, а ленивый эффект не тратит время на старте.")
    body(document, "Влияние на производительность и масштабируемость: пул ограничивает пиковое число "
                   "объектов и убирает GC-пики в бою; кэш снимает повторные вычисления с главного потока; "
                   "lazy loading уменьшает время старта и потребление памяти. Ограничения: Singleton — "
                   "глобальное состояние (нужен один экземпляр на сессию), пул нужно прогревать и чистить "
                   "при смене уровня, кэш требует инвалидации, а для больших проектов Resources стоит "
                   "заменить на Addressables — интерфейс AssetLoader при этом сохранится.")

    heading(document, "Вывод")
    body(document, "В работе спроектирован и реализован прототип мини-аркады с архитектурой, ориентированной "
                   "на оптимизацию: Singleton и события разделяют состояние и UI, Object Pool убирает "
                   "создание объектов из горячего цикла, асинхронная загрузка не блокирует кадр, кэш "
                   "вычислений и lazy loading экономят CPU, время старта и память. Замеры подтверждают "
                   "выигрыш: пул быстрее Instantiate/Destroy в 5.8 раза, кэш ускоряет повторные вычисления "
                   "в 8 раз. Архитектура допускает замену Resources на Addressables и расширение пула "
                   "без изменения игрового кода.")

    document.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
