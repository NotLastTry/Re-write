#!/usr/bin/env python3
"""Презентация к курсовой работе (PPTX)."""

import os
import sys

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

DARK = RGBColor(0x1F, 0x33, 0x55)
ACCENT = RGBColor(0xC0, 0x50, 0x4D)
GRAY = RGBColor(0x55, 0x55, 0x55)
LIGHT = RGBColor(0xF4, 0xF6, 0xFA)


def add_slide(prs):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = LIGHT
    return slide


def add_title(slide, text, size=30):
    box = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.1), Inches(0.9))
    frame = box.text_frame
    frame.word_wrap = True
    paragraph = frame.paragraphs[0]
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = True
    run.font.name = "Arial"
    run.font.color.rgb = DARK
    line = slide.shapes.add_shape(1, Inches(0.6), Inches(1.22), Inches(12.1), Inches(0.05))
    line.fill.solid()
    line.fill.fore_color.rgb = ACCENT
    line.line.fill.background()


def add_bullets(slide, items, left=0.7, top=1.45, width=6.0, size=18):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.6))
    frame = box.text_frame
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.space_after = Pt(10)
        run = paragraph.add_run()
        run.text = "• " + item
        run.font.size = Pt(size)
        run.font.name = "Arial"
        run.font.color.rgb = GRAY


def add_table(slide, headers, rows, left=0.7, top=1.5, width=11.9, height=4.8, size=14):
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top),
                                   Inches(width), Inches(height))
    table = shape.table
    for index, header in enumerate(headers):
        cell = table.cell(0, index)
        cell.text = header
        paragraph = cell.text_frame.paragraphs[0]
        paragraph.alignment = PP_ALIGN.CENTER
        run = paragraph.runs[0]
        run.font.size = Pt(size)
        run.font.bold = True
        run.font.name = "Arial"
        run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        cell.fill.solid()
        cell.fill.fore_color.rgb = DARK
    for row_index, row in enumerate(rows):
        for column_index, value in enumerate(row):
            cell = table.cell(row_index + 1, column_index)
            cell.text = str(value)
            paragraph = cell.text_frame.paragraphs[0]
            paragraph.alignment = PP_ALIGN.LEFT if column_index == 0 else PP_ALIGN.CENTER
            run = paragraph.runs[0]
            run.font.size = Pt(size - 1)
            run.font.name = "Arial"
            run.font.color.rgb = GRAY
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF)


def add_image(slide, path, left, top, width):
    slide.shapes.add_picture(path, Inches(left), Inches(top), width=Inches(width))


def build(course_dir, output_path):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # 1
    slide = add_slide(prs)
    box = slide.shapes.add_textbox(Inches(0.9), Inches(1.6), Inches(11.5), Inches(1.2))
    run = box.text_frame.paragraphs[0].add_run()
    run.text = "КУРСОВАЯ РАБОТА"
    run.font.size = Pt(44)
    run.font.bold = True
    run.font.name = "Arial"
    run.font.color.rgb = DARK

    box = slide.shapes.add_textbox(Inches(0.9), Inches(2.8), Inches(11.5), Inches(1.6))
    frame = box.text_frame
    frame.word_wrap = True
    run = frame.paragraphs[0].add_run()
    run.text = "Оптимизация игрового проекта Re-write на Unity"
    run.font.size = Pt(28)
    run.font.name = "Arial"
    run.font.color.rgb = ACCENT

    box = slide.shapes.add_textbox(Inches(0.9), Inches(4.6), Inches(11.5), Inches(1.6))
    frame = box.text_frame
    for index, text in enumerate(["Методы оптимизации игровых проектов",
                                  "Нагорнов А.В., группа 231-339",
                                  "Москва, 2026"]):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        run = paragraph.add_run()
        run.text = text
        run.font.size = Pt(18)
        run.font.name = "Arial"
        run.font.color.rgb = GRAY

    # 2
    slide = add_slide(prs)
    add_title(slide, "Проблема и цель")
    add_bullets(slide, [
        "Воксельный мир строится в рантайме: стриминг колонн, правки блоков, до 12 подмешей на чанк",
        "Пики: правка блока 23 мс, телепорт 195 мс, 116 тыс. треугольников, 305 МБ памяти",
        "Цель — оптимизировать проект и подтвердить эффект замерами «до/после» на релизных сборках",
        "Три направления: CPU и логика, рендеринг, память и загрузка",
    ], size=20)

    # 3
    slide = add_slide(prs)
    add_title(slide, "Методика измерений")
    add_bullets(slide, [
        "Релизная сборка Windows x64, 1600×900, vsync off, свободный GPU",
        "Маршрут: загрузка → простой → ходьба → обзор → телепорт → правка",
        "Три прогона, в отчёт — средние; метрики: кадр, p95, max, геометрия, память, загрузка",
        "Инструменты: Unity Profiler, Frame Debugger, Memory Profiler, собственный харнесс",
    ], size=20)

    # 4
    slide = add_slide(prs)
    add_title(slide, "Исходное состояние")
    add_table(slide,
              ["Метрика", "До"],
              [
                  ["Правка блока", "23.2 мс"],
                  ["Пик телепорта", "194.9 мс"],
                  ["Подмеши (draw calls)", "413"],
                  ["Треугольники", "116 296"],
                  ["Загрузка мира", "151 мс"],
                  ["Память", "305 МБ"],
              ], top=1.5, height=4.9, size=16)

    # 5
    slide = add_slide(prs)
    add_title(slide, "CPU и логика")
    add_bullets(slide, [
        "Пакетная пересборка правок: одна пересборка на кадр вместо пяти",
        "Отложенный кукинг коллайдеров после серии правок",
        "Очереди мешей по 2 чанка за кадр, пул чанков вместо Destroy",
        "Кэш буферов пещер",
    ], width=6.2, size=17)
    add_table(slide,
              ["Метрика", "До", "После"],
              [
                  ["Правка", "23.2 мс", "3.5 мс"],
                  ["Пик телепорта", "194.9 мс", "30.8 мс"],
                  ["Загрузка", "151 мс", "136 мс"],
              ], left=7.0, top=1.6, width=5.6, height=3.4, size=14)

    # 6
    slide = add_slide(prs)
    add_title(slide, "Рендеринг: LOD чанков")
    add_bullets(slide, [
        "Дальние чанки — упрощённый меш с шагом 2/4 блока",
        "Компактный набор подмешей: только используемые материалы",
        "LOD-меши собираются заранее, переключение без рывков",
    ], width=6.2, size=18)
    add_table(slide,
              ["Метрика", "До", "После"],
              [
                  ["Подмеши", "413", "220"],
                  ["Треугольники", "116 296", "61 866"],
                  ["Кадр в обзоре", "3.71 мс", "3.55 мс"],
              ], left=7.0, top=1.6, width=5.6, height=3.4, size=14)

    # 7
    slide = add_slide(prs)
    add_title(slide, "Память и загрузка")
    add_bullets(slide, [
        "Пул чанков: нет Destroy/Instantiate в стриминге",
        "Кэш буферов пещер и предзагрузка LOD-мешей",
        "Память стабильна: 305 → 307 МБ",
        "Ограничение: managed-аллокации обновления мешей (GC)",
    ], size=20)

    # 8
    slide = add_slide(prs)
    add_title(slide, "Итоговые результаты")
    add_table(slide,
              ["Метрика", "До", "После", "Δ"],
              [
                  ["Правка блока", "23.2 мс", "3.5 мс", "−85 %"],
                  ["Пик телепорта", "194.9 мс", "30.8 мс", "−84 %"],
                  ["Подмеши", "413", "220", "−47 %"],
                  ["Треугольники", "116 296", "61 866", "−47 %"],
                  ["Загрузка", "151 мс", "136 мс", "−10 %"],
                  ["Память", "305 МБ", "307 МБ", "стабильна"],
              ], top=1.45, height=5.2, size=15)

    # 9
    slide = add_slide(prs)
    add_title(slide, "Выводы")
    add_bullets(slide, [
        "Цель достигнута: эффект подтверждён тремя прогонами «до/после»",
        "Наибольший выигрыш — логика правки блоков и стриминг (−85 % и −84 %)",
        "LOD сократил геометрию и подмеши почти вдвое",
        "Дальше: пул мешей, NativeArray, атлас материалов, агрессивнее LOD",
    ], size=20)

    # 10
    slide = add_slide(prs)
    box = slide.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.3), Inches(1.2))
    run = box.text_frame.paragraphs[0].add_run()
    run.text = "Спасибо за внимание!"
    run.font.size = Pt(40)
    run.font.bold = True
    run.font.name = "Arial"
    run.font.color.rgb = DARK
    box = slide.shapes.add_textbox(Inches(1.0), Inches(4.1), Inches(11.3), Inches(0.8))
    run = box.text_frame.paragraphs[0].add_run()
    run.text = "Нагорнов А.В., группа 231-339"
    run.font.size = Pt(20)
    run.font.name = "Arial"
    run.font.color.rgb = GRAY

    prs.save(output_path)
    print("Сохранено:", output_path)


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
