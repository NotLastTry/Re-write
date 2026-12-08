import sys

from docx import Document

path = sys.argv[1]
doc = Document(path)

start = None
for index, paragraph in enumerate(doc.paragraphs):
    if paragraph.style.name == "Heading 1" and paragraph.text.strip().startswith("Библиографический"):
        start = index
        break

if start is None:
    raise SystemExit("heading not found")

sources = [
    "1. Unity Technologies. Unity Manual: Profiler [Электронный ресурс]. — URL: "
    "https://docs.unity3d.com/Manual/Profiler.html (дата обращения: 08.12.2026).",
    "2. Unity Technologies. Unity Manual: Frame Debugger [Электронный ресурс]. — URL: "
    "https://docs.unity3d.com/Manual/FrameDebugger.html (дата обращения: 08.12.2026).",
    "3. Unity Technologies. Unity Manual: Memory Profiler [Электронный ресурс]. — URL: "
    "https://docs.unity3d.com/Manual/ProfilerMemory.html (дата обращения: 08.12.2026).",
    "4. Unity Technologies. High Definition Render Pipeline: документация пакета [Электронный ресурс]. — URL: "
    "https://docs.unity3d.com/Packages/com.unity.render-pipelines.high-definition@17.0/manual/index.html "
    "(дата обращения: 08.12.2026).",
    "5. Unity Technologies. Unity Manual: Job System [Электронный ресурс]. — URL: "
    "https://docs.unity3d.com/Manual/JobSystem.html (дата обращения: 08.12.2026).",
]

items = []
for index in range(start + 1, len(doc.paragraphs)):
    paragraph = doc.paragraphs[index]
    if paragraph.style.name == "Heading 1":
        break
    if paragraph.text.strip():
        items.append(paragraph)

if len(items) < len(sources):
    raise SystemExit("not enough bibliography items")

for paragraph, text in zip(items, sources):
    if paragraph.runs:
        paragraph.runs[0].text = text
        for run in paragraph.runs[1:]:
            run._element.getparent().remove(run._element)
    else:
        paragraph.add_run(text)

for paragraph in items[len(sources):]:
    paragraph._element.getparent().remove(paragraph._element)

doc.save(path)
print("updated")
