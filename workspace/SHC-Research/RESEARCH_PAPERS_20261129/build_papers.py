"""Assemble publication drafts using PaperOrchestra's local input loader."""

import argparse
import hashlib
import importlib.util
import json
import re
from pathlib import Path
from urllib.parse import unquote

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.shared import Inches, Pt, RGBColor
from PIL import Image


WORK = Path(__file__).resolve().parent
REFERENCE = WORK / "paper_orchestra_reference"
FIGURE = re.compile(r"^!\[([^\]]*)\]\((.+)\)\s*$")
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\[[^\]]+\]\((?:https?://(?:[^()\s]|\([^()\s]+\))+|[^)]+)\))")
SEPARATOR = re.compile(r"^:?-{3,}:?$")


def load_upstream():
    path = REFERENCE / "utils-common_utils.py"
    spec = importlib.util.spec_from_file_location("paper_orchestra_common_utils", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def figure_path(source, target):
    target = unquote(target.strip().strip("<>"))
    path = (source.parent / target).resolve()
    path.relative_to(WORK.parent.parent)
    if not path.is_file():
        raise FileNotFoundError(path)
    return path


def inline(paragraph, text):
    for part in INLINE.split(text):
        if part.startswith("**") and part.endswith("**"):
            paragraph.add_run(part[2:-2]).bold = True
        elif part.startswith("*") and part.endswith("*"):
            paragraph.add_run(part[1:-1]).italic = True
        elif part.startswith("`") and part.endswith("`"):
            paragraph.add_run(part[1:-1])
        elif match := re.fullmatch(r"\[([^\]]+)\]\((.+)\)", part):
            label, target = match.groups()
            if target.startswith(("https://", "http://")):
                link = OxmlElement("w:hyperlink")
                link.set(qn("r:id"), paragraph.part.relate_to(target, RELATIONSHIP_TYPE.HYPERLINK, is_external=True))
                run = OxmlElement("w:r")
                style = OxmlElement("w:rPr")
                color = OxmlElement("w:color")
                color.set(qn("w:val"), "194D68")
                style.append(color)
                run.append(style)
                t = OxmlElement("w:t")
                t.text = label
                run.append(t)
                link.append(run)
                paragraph._p.append(link)
            else:
                paragraph.add_run(label)
        else:
            paragraph.add_run(part)


def paper_styles(doc, tag):
    sec = doc.sections[0]
    sec.page_height = Inches(11.69)
    sec.page_width = Inches(8.27)
    sec.left_margin = sec.right_margin = Inches(0.86)
    sec.top_margin = Inches(0.87)
    sec.bottom_margin = Inches(0.83)
    sec.header_distance = Inches(0.42)
    sec.footer_distance = Inches(0.42)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Cambria"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string("1B1D20")
    normal.paragraph_format.space_after = Pt(7)
    normal.paragraph_format.line_spacing = 1.14
    styles["Title"].font.name = "Cambria"
    styles["Title"].font.size = Pt(25)
    styles["Title"].font.bold = True
    styles["Title"].font.color.rgb = RGBColor.from_string("000000")
    styles["Title"].paragraph_format.space_after = Pt(15)
    title_properties = styles["Title"]._element.get_or_add_pPr()
    for existing in title_properties.findall(qn("w:pBdr")):
        title_properties.remove(existing)
    borders = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right", "between", "bar"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"), "nil")
        borders.append(border)
    title_properties.append(borders)
    for rank in range(1, 4):
        st = styles[f"Heading {rank}"]
        st.font.name = "Cambria"
        st.font.size = Pt(14 if rank == 1 else 12)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string("182735")
        st.paragraph_format.space_before = Pt(13 if rank == 1 else 10)
        st.paragraph_format.space_after = Pt(4)
    for name, size in (("Figure Caption", 9), ("Table Cell", 9), ("Manuscript Marker", 9)):
        st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = normal
        st.font.size = Pt(size)
        st.paragraph_format.space_after = Pt(4)
        st.paragraph_format.line_spacing = 1.04
    header = sec.header.paragraphs[0]
    header.style = styles["Manuscript Marker"]
    header.add_run(tag)
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    footer.style = styles["Manuscript Marker"]
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    footer._p.append(fld)


def pipe_cells(line):
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def add_table(doc, rows):
    headers = rows[0]
    table = doc.add_table(rows=0, cols=len(headers))
    table.style = "Light Shading Accent 1"
    content_rows = [headers] + rows[2:]
    for index, row in enumerate(content_rows):
        if len(row) != len(headers):
            raise ValueError(f"Table column mismatch in {row}")
        tr = table.add_row()
        properties = tr._tr.get_or_add_trPr()
        properties.append(OxmlElement("w:cantSplit"))
        if index == 0:
            properties.append(OxmlElement("w:tblHeader"))
        for cell, item in zip(tr.cells, row):
            par = cell.paragraphs[0]
            par.style = doc.styles["Table Cell"]
            if len(content_rows) <= 8 and index < len(content_rows) - 1:
                par.paragraph_format.keep_with_next = True
            inline(par, item.replace(r"\|", "|"))
            if index == 0:
                for run in par.runs:
                    run.bold = True
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def render_document(source, doc_target, tag, upstream):
    raw = upstream.load_md_file(str(source))
    if raw is None or "\ufffd" in raw:
        raise ValueError(f"Input encoding not verified for {source}")
    lines = raw.splitlines()
    title = next(line[2:] for line in lines if line.startswith("# "))
    doc = Document()
    doc.core_properties.title = title
    doc.core_properties.subject = tag
    doc.core_properties.author = ""
    doc.core_properties.last_modified_by = ""
    paper_styles(doc, tag)
    figures = []
    cursor = 0
    while cursor < len(lines):
        current = lines[cursor].strip()
        if not current or current == "---":
            cursor += 1
            continue
        if match := FIGURE.match(current):
            caption, target = match.groups()
            caption = re.sub(r"^Figure \d+\.\s*", "", caption)
            path = figure_path(source, target)
            with Image.open(path) as img:
                width, height = img.size
            figure = doc.add_paragraph()
            figure.alignment = WD_ALIGN_PARAGRAPH.CENTER
            figure.paragraph_format.keep_with_next = True
            picture = figure.add_run().add_picture(str(path), width=Inches(min(6.44, 4.22 * width / height)))
            picture._inline.docPr.set("descr", caption)
            figures.append({"figure": len(figures) + 1, "source": target, "caption": caption,
                            "bytes": path.stat().st_size, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
            cap = doc.add_paragraph(style="Figure Caption")
            inline(cap, f"**Figure {len(figures)}.** {caption}")
        elif current.startswith("# "):
            inline(doc.add_paragraph(style="Title"), current[2:])
        elif current.startswith("##"):
            label = current.lstrip("#").strip()
            level = min(3, len(current) - len(current.lstrip("#")) - 1)
            inline(doc.add_heading(level=level), label)
        elif current.startswith("|") and cursor + 1 < len(lines) and all(
            SEPARATOR.fullmatch(cell) for cell in pipe_cells(lines[cursor + 1])
        ):
            rows = [pipe_cells(current)]
            while cursor + 1 < len(lines) and lines[cursor + 1].lstrip().startswith("|"):
                cursor += 1
                rows.append(pipe_cells(lines[cursor]))
            add_table(doc, rows)
        elif current.startswith(("- ", "* ")):
            inline(doc.add_paragraph(style="List Bullet"), current[2:])
        elif re.match(r"^(?:\[\d+\]|\d+\.)\s", current):
            entry = doc.add_paragraph()
            entry.paragraph_format.left_indent = Inches(0.23)
            entry.paragraph_format.first_line_indent = Inches(-0.23)
            inline(entry, current)
        else:
            body = [current]
            while cursor + 1 < len(lines):
                more = lines[cursor + 1].strip()
                if not more or more.startswith(("#", "![", "|", "- ", "* ", "[")):
                    break
                cursor += 1
                body.append(more)
            inline(doc.add_paragraph(), " ".join(body))
        cursor += 1
    doc.save(doc_target)
    return {"title": title, "markdown": source.name, "docx": doc_target.name,
            "markdown_sha256": hashlib.sha256(source.read_bytes()).hexdigest(), "figures": figures}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paper", choices=("mechanics", "transport", "workflow"), nargs="+")
    args = parser.parse_args()
    upstream = load_upstream()
    tags = {"mechanics": "Numerical verification of capsule mechanics",
            "transport": "Numerical verification of prescribed aperture transport",
            "workflow": "Scientific admission and research reproducibility"}
    for paper in args.paper:
        source = WORK / f"{paper}_manuscript.md"
        docx = WORK / f"{paper}_manuscript.docx"
        result = render_document(source, docx, tags[paper], upstream)
        receipt = WORK / "supplement" / f"{paper}_figure_provenance.json"
        receipt.parent.mkdir(exist_ok=True)
        receipt.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"{paper} {len(result['figures'])} figures")


if __name__ == "__main__":
    main()
