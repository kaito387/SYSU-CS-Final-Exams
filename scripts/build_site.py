#!/usr/bin/env python3
from collections import defaultdict
from html import escape
from pathlib import Path
import re
from shutil import copy2, rmtree
from string import Template
from urllib.parse import quote


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "site"
OUTPUT = ROOT / "_site"
GRADES = "一二三四五六七八九"
FORMAT_LABELS = {
    ".pdf": "PDF", ".png": "PNG", ".jpg": "JPG", ".jpeg": "JPEG",
    ".webp": "WebP", ".gif": "GIF", ".doc": "DOC", ".docx": "DOCX",
    ".md": "MD", ".txt": "TXT", ".ppt": "PPT", ".pptx": "PPTX",
    ".xls": "XLS", ".xlsx": "XLSX", ".zip": "ZIP", ".rar": "RAR", ".7z": "7Z",
}
DOWNLOAD_FORMATS = {".doc", ".docx", ".ppt", ".pptx", ".xls", ".xlsx", ".zip", ".rar", ".7z"}
GENERAL = "学期资料"


def collect_materials():
    semesters = defaultdict(lambda: defaultdict(list))
    folders = sorted(
        (folder for folder in ROOT.iterdir()
         if folder.is_dir() and not folder.is_symlink()
         and re.fullmatch(f"大[{GRADES}][上下]", folder.name)),
        key=lambda folder: (GRADES.index(folder.name[1]), folder.name[2] == "下"),
    )
    for folder in folders:
        for file in sorted(folder.rglob("*"), key=lambda file: file.as_posix().casefold()):
            parts = file.relative_to(folder).parts
            if (not file.is_file() or file.suffix.lower() not in FORMAT_LABELS
                    or any(part.startswith(".") for part in parts)
                    or any(parent.is_symlink() for parent in (file, *file.parents) if parent != ROOT)):
                continue
            course = parts[0] if len(parts) > 1 else GENERAL
            semesters[folder.name][course].append(file)
    return semesters


def render_file(file, semester, course):
    relative = file.relative_to(ROOT)
    target = OUTPUT / "materials" / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    copy2(file, target)
    href = "./materials/" + quote(relative.as_posix())
    suffix = file.suffix.lower()
    label = FORMAT_LABELS[suffix]
    parent = "/".join(relative.parts[2:-1]) if course != GENERAL else ""
    subfolder = f'<span class="subfolder">{escape(parent)}</span>' if parent else ""
    action = "下载" if suffix in DOWNLOAD_FORMATS else "打开"
    attributes = " download" if action == "下载" else ' target="_blank" rel="noopener"'
    search = escape(f"{semester} {course} {parent} {file.name}", quote=True)
    return (
        f'<li class="material" data-search="{search}">'
        f'<a class="material-link" href="{href}"{attributes}>'
        f'<span class="format">{label}</span>'
        f'<span class="file-name"><span>{escape(file.name)}</span>{subfolder}</span>'
        f'<span class="open-file" aria-hidden="true">{action} {"↓" if action == "下载" else "↗"}</span>'
        f'</a></li>'
    )


def render_catalog(semesters):
    sections = []
    for index, (semester, courses) in enumerate(semesters.items(), start=1):
        groups = []
        for course, files in sorted(courses.items(), key=lambda item: (item[0] != GENERAL, item[0])):
            rows = "".join(render_file(file, semester, course) for file in files)
            groups.append(
                f'<details class="course" data-course="{escape(course, quote=True)}">'
                f'<summary><span class="chevron" aria-hidden="true"></span>'
                f'<span>{escape(course)}</span><span class="course-count">{len(files)} 份</span></summary>'
                f'<ul class="file-list">{rows}</ul></details>'
            )
        sections.append(
            f'<section class="semester" data-semester="{escape(semester, quote=True)}" '
            f'aria-labelledby="semester-{index}">'
            f'<h2 id="semester-{index}">{escape(semester)}</h2>'
            f'<div class="courses">{"".join(groups)}</div></section>'
        )
    return "\n".join(sections)


def main():
    semesters = collect_materials()
    if OUTPUT.exists():
        rmtree(OUTPUT)
    OUTPUT.mkdir()
    catalog = render_catalog(semesters)
    total = sum(len(files) for courses in semesters.values() for files in courses.values())
    options = "".join(f'<option value="{escape(name)}">{escape(name)}</option>' for name in semesters)
    template = Template((SOURCE / "index.html").read_text(encoding="utf-8"))
    page = template.substitute(catalog=catalog, semester_options=options, total=total)
    (OUTPUT / "index.html").write_text(page, encoding="utf-8")
    for asset in ("style.css", "catalog.js"):
        copy2(SOURCE / asset, OUTPUT / asset)
    print(f"Built {total} resources across {len(semesters)} semesters in {OUTPUT}")


if __name__ == "__main__":
    main()
