import re
import uuid
from pathlib import Path
from typing import List

from docx import Document
from docx.document import Document as DocumentType
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


class DocumentTool:

    def __init__(self):
        self.output_directory = Path("generated")
        self.output_directory.mkdir(
            parents=True,
            exist_ok=True,
        )

    def create_document(
        self,
        title: str,
        content: str,
    ) -> tuple[str, str]:

        document_id = str(uuid.uuid4())[:8]
        file_name = f"{document_id}.docx"
        file_path = self.output_directory / file_name

        document = Document()

        self._configure_document(document)

        self._add_title(
            document=document,
            title=title,
        )

        self._add_content(
            document=document,
            content=content,
        )

        document.save(file_path)

        return document_id, str(file_path)

    def _configure_document(
        self,
        document: DocumentType,
    ) -> None:

        section = document.sections[0]

        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.85)
        section.right_margin = Inches(0.85)

        normal_style = document.styles["Normal"]
        normal_style.font.name = "Arial"
        normal_style.font.size = Pt(10.5)

        normal_style.paragraph_format.space_after = Pt(6)
        normal_style.paragraph_format.line_spacing = 1.08

        heading_settings = [
            ("Heading 1", 16),
            ("Heading 2", 13),
            ("Heading 3", 11),
        ]

        for style_name, size in heading_settings:
            style = document.styles[style_name]

            style.font.name = "Arial"
            style.font.size = Pt(size)
            style.font.bold = True

            style.paragraph_format.space_before = Pt(12)
            style.paragraph_format.space_after = Pt(6)

    def _add_title(
        self,
        document: DocumentType,
        title: str,
    ) -> None:

        paragraph = document.add_paragraph()

        paragraph.alignment = (
            WD_ALIGN_PARAGRAPH.CENTER
        )

        run = paragraph.add_run(
            self._clean_markdown(title)
        )

        run.bold = True
        run.font.name = "Arial"
        run.font.size = Pt(20)

        document.add_paragraph()

    def _add_content(
        self,
        document: DocumentType,
        content: str,
    ) -> None:

        lines = content.splitlines()
        index = 0

        while index < len(lines):

            stripped_line = lines[index].strip()

            if not stripped_line:
                index += 1
                continue

            if stripped_line == "---":
                index += 1
                continue

            if self._is_internal_message(stripped_line):
                index += 1
                continue

            # -----------------------------
            # MARKDOWN TABLE
            # -----------------------------

            if self._is_table_row(stripped_line):

                table_lines = []

                while (
                    index < len(lines)
                    and self._is_table_row(
                        lines[index].strip()
                    )
                ):
                    table_lines.append(
                        lines[index].strip()
                    )

                    index += 1

                self._add_markdown_table(
                    document=document,
                    table_lines=table_lines,
                )

                continue

            # -----------------------------
            # TASK SECTION HEADING
            # -----------------------------

            task_match = re.match(
                r"^(?:\*\*)?"
                r"Task\s*(\d+)\s*:\s*"
                r"(.+?)"
                r"(?:\*\*)?$",
                stripped_line,
                re.IGNORECASE,
            )

            if task_match:

                task_number = task_match.group(1)

                task_title = self._clean_markdown(
                    task_match.group(2)
                )

                document.add_heading(
                    f"{task_number}. {task_title}",
                    level=1,
                )

                index += 1
                continue

            # -----------------------------
            # MARKDOWN HEADINGS
            # -----------------------------

            if stripped_line.startswith("### "):

                document.add_heading(
                    self._clean_markdown(
                        stripped_line[4:]
                    ),
                    level=3,
                )

                index += 1
                continue

            if stripped_line.startswith("## "):

                document.add_heading(
                    self._clean_markdown(
                        stripped_line[3:]
                    ),
                    level=2,
                )

                index += 1
                continue

            if stripped_line.startswith("# "):

                document.add_heading(
                    self._clean_markdown(
                        stripped_line[2:]
                    ),
                    level=1,
                )

                index += 1
                continue

            # -----------------------------
            # BOLD-ONLY SUBHEADING
            # -----------------------------

            if re.fullmatch(
                r"\*\*.+\*\*",
                stripped_line,
            ):

                document.add_heading(
                    self._clean_markdown(
                        stripped_line
                    ),
                    level=2,
                )

                index += 1
                continue

            # -----------------------------
            # BULLET LIST
            # -----------------------------

            if stripped_line.startswith(
                ("- ", "• ")
            ):

                paragraph = document.add_paragraph(
                    style="List Bullet"
                )

                self._add_formatted_text(
                    paragraph=paragraph,
                    text=stripped_line[2:],
                )

                index += 1
                continue

            # -----------------------------
            # NUMBERED LIST
            # -----------------------------

            if re.match(
                r"^\d+\.\s",
                stripped_line,
            ):

                paragraph = document.add_paragraph(
                    style="List Number"
                )

                text = re.sub(
                    r"^\d+\.\s*",
                    "",
                    stripped_line,
                )

                self._add_formatted_text(
                    paragraph=paragraph,
                    text=text,
                )

                index += 1
                continue

            # -----------------------------
            # NORMAL PARAGRAPH
            # -----------------------------

            paragraph = document.add_paragraph()

            self._add_formatted_text(
                paragraph=paragraph,
                text=stripped_line,
            )

            index += 1

    def _is_table_row(
        self,
        line: str,
    ) -> bool:

        return (
            line.startswith("|")
            and line.endswith("|")
        )

    def _is_separator_row(
        self,
        cells: List[str],
    ) -> bool:

        if not cells:
            return False

        return all(
            re.fullmatch(
                r":?-{3,}:?",
                cell.strip(),
            )
            is not None
            for cell in cells
        )

    def _parse_table_row(
        self,
        line: str,
    ) -> List[str]:

        return [
            cell.strip()
            for cell in line.strip("|").split("|")
        ]

    def _add_markdown_table(
        self,
        document: DocumentType,
        table_lines: List[str],
    ) -> None:

        parsed_rows = [
            self._parse_table_row(line)
            for line in table_lines
        ]

        rows = [
            row
            for row in parsed_rows
            if not self._is_separator_row(row)
        ]

        if not rows:
            return

        column_count = max(
            len(row)
            for row in rows
        )

        table = document.add_table(
            rows=len(rows),
            cols=column_count,
        )

        table.style = "Table Grid"

        for row_index, row_data in enumerate(rows):

            row = table.rows[row_index]

            for column_index in range(column_count):

                cell = row.cells[column_index]

                cell.vertical_alignment = (
                    WD_CELL_VERTICAL_ALIGNMENT.CENTER
                )

                cell_text = (
                    row_data[column_index]
                    if column_index < len(row_data)
                    else ""
                )

                self._add_table_cell_content(
                    cell=cell,
                    text=cell_text,
                    is_header=row_index == 0,
                )

        document.add_paragraph()

    def _add_table_cell_content(
        self,
        cell,
        text: str,
        is_header: bool,
    ) -> None:

        cell.text = ""

        parts = re.split(
            r"<br\s*/?>",
            text,
            flags=re.IGNORECASE,
        )

        for index, part in enumerate(parts):

            if index == 0:
                paragraph = cell.paragraphs[0]
            else:
                paragraph = cell.add_paragraph()

            paragraph.paragraph_format.space_after = Pt(2)

            clean_text = self._clean_markdown(
                part.strip()
            )

            run = paragraph.add_run(clean_text)

            run.font.name = "Arial"
            run.font.size = Pt(9)

            if is_header:
                run.bold = True

    def _add_formatted_text(
        self,
        paragraph,
        text: str,
    ) -> None:

        pattern = r"(\*\*.*?\*\*|\*.*?\*|`.*?`)"

        parts = re.split(
            pattern,
            text,
        )

        for part in parts:

            if not part:
                continue

            if (
                part.startswith("**")
                and part.endswith("**")
            ):

                run = paragraph.add_run(
                    part[2:-2]
                )

                run.bold = True
                continue

            if (
                part.startswith("*")
                and part.endswith("*")
            ):

                run = paragraph.add_run(
                    part[1:-1]
                )

                run.italic = True
                continue

            if (
                part.startswith("`")
                and part.endswith("`")
            ):

                paragraph.add_run(
                    part[1:-1]
                )

                continue

            paragraph.add_run(part)

    def _is_internal_message(
        self,
        line: str,
    ) -> bool:

        internal_patterns = [
            r"^End of execution plan",
            r"^All tasks have been completed",
            r"^All tasks have been addressed",
            r"^Execution completed",
        ]

        return any(
            re.search(
                pattern,
                line,
                re.IGNORECASE,
            )
            for pattern in internal_patterns
        )

    def _clean_markdown(
        self,
        text: str,
    ) -> str:

        text = re.sub(
            r"\*\*(.*?)\*\*",
            r"\1",
            text,
        )

        text = re.sub(
            r"\*(.*?)\*",
            r"\1",
            text,
        )

        text = text.replace("`", "")

        return text.strip()