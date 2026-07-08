from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os


class PDFGenerator:
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output.directory) / "pdf"
        self.book_title = config.book.title
        self.book_author = config.book.author
        self.book_version = config.book.version
        self._register_fonts()
        self.elements = []
        self.toc_entries = []

    def _register_fonts(self):
        fonts = [
            ('SimHei', 'simhei.ttf'),
            ('SimSun', 'simsun.ttc'),
            ('MicrosoftYaHei', 'msyh.ttc'),
        ]
        for font_name, file_name in fonts:
            paths = [
                os.path.join(os.environ.get('WINDIR', 'C:\\Windows'), 'Fonts', file_name),
                f'/Library/Fonts/{file_name}',
                f'/usr/share/fonts/truetype/wqy/{file_name}',
            ]
            for path in paths:
                if os.path.exists(path):
                    pdfmetrics.registerFont(TTFont(font_name, path))
                    break

    def add_heading1(self, text: str):
        style = ParagraphStyle(
            'Heading1',
            fontName='SimHei',
            fontSize=16,
            leading=24,
            bold=True,
            alignment=TA_CENTER,
            spaceAfter=12,
        )
        self.elements.append(Paragraph(text, style))
        self.elements.append(Spacer(1, 12))
        self.toc_entries.append((0, text))
        return self

    def add_heading2(self, text: str):
        style = ParagraphStyle(
            'Heading2',
            fontName='SimHei',
            fontSize=14,
            leading=20,
            bold=True,
            alignment=TA_LEFT,
            spaceBefore=8,
            spaceAfter=6,
        )
        self.elements.append(Paragraph(text, style))
        self.elements.append(Spacer(1, 6))
        self.toc_entries.append((1, text))
        return self

    def add_paragraph(self, text: str):
        style = ParagraphStyle(
            'BodyText',
            fontName='SimSun',
            fontSize=11,
            leading=18,
            alignment=TA_LEFT,
            firstLineIndent=22,
        )
        self.elements.append(Paragraph(text, style))
        self.elements.append(Spacer(1, 8))
        return self

    def add_page_break(self):
        self.elements.append(PageBreak())
        return self

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.pdf"

        self.output_dir.mkdir(parents=True, exist_ok=True)
        output_path = self.output_dir / filename

        doc = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            leftMargin=50,
            rightMargin=50,
            topMargin=50,
            bottomMargin=50,
        )

        title_style = ParagraphStyle(
            'Title',
            fontName='SimHei',
            fontSize=22,
            leading=32,
            bold=True,
            alignment=TA_CENTER,
        )
        meta_style = ParagraphStyle(
            'Meta',
            fontName='SimSun',
            fontSize=10,
            leading=16,
            alignment=TA_CENTER,
        )
        toc1_style = ParagraphStyle(
            'TOC1',
            fontName='SimHei',
            fontSize=12,
            leading=16,
            alignment=TA_LEFT,
        )
        toc2_style = ParagraphStyle(
            'TOC2',
            fontName='SimHei',
            fontSize=11,
            leading=14,
            alignment=TA_LEFT,
            leftIndent=20,
        )

        cover = [
            Spacer(1, 100),
            Paragraph(self.book_title, title_style),
            Spacer(1, 20),
            Paragraph(f"作者：{self.book_author}", meta_style),
            Paragraph(f"版本：{self.book_version}", meta_style),
            Spacer(1, 100),
        ]

        toc_page = [
            Spacer(1, 50),
            Paragraph("目录", title_style),
            Spacer(1, 30),
        ]
        for level, text in self.toc_entries:
            if level == 0:
                toc_page.append(Paragraph(text, toc1_style))
            else:
                toc_page.append(Paragraph(text, toc2_style))

        story = cover + [PageBreak()] + toc_page + [PageBreak()] + self.elements
        doc.build(story)

        return output_path
