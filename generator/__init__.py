from pathlib import Path

from generator.llm import LLM
from generator.markdown import MarkdownGenerator
from generator.word import WordGenerator
from generator.pdf import PDFGenerator
from checkpoint import Checkpoint
from prompt import load_prompt


class BookGenerator:
    def __init__(self, config):
        self.config = config
        self.llm = LLM(config)
        self.checkpoint = Checkpoint(config)
        self.chapters = []

    def add_chapter(self, title: str, content: str = None):
        self.chapters.append({"title": title, "content": content})
        return self

    def generate_chapter_content(self, chapter_index: int) -> str:
        chapter = self.chapters[chapter_index]
        topic = chapter["title"]

        system_prompt = load_prompt('system')
        chapter_prompt = load_prompt('chapter')
        chapter_prompt = chapter_prompt.replace('{{topic}}', topic)
        chapter_prompt = chapter_prompt.replace('{{word_count}}', '2000')

        full_prompt = f"{system_prompt}\n\n{chapter_prompt}"
        content = self.llm.generate(full_prompt)
        self.chapters[chapter_index]["content"] = content
        return content

    def generate_all(self):
        start_chapter = 0
        if self.config.checkpoint.enabled:
            resume_state = self.checkpoint.resume()
            start_chapter = resume_state.get('chapter', 0)

        for i in range(start_chapter, len(self.chapters)):
            self.checkpoint.save(current_chapter=i, current_task=f"Generating chapter {i+1}")
            content = self.generate_chapter_content(i)
            self.checkpoint.add_progress(i, content[:100])

        self.checkpoint.save(current_chapter=len(self.chapters), current_task="Generation complete")
        return self

    def save_markdown(self, filename: str = None):
        md = MarkdownGenerator(self.config)
        for chapter in self.chapters:
            if chapter["content"]:
                md.create_chapter(chapter["title"]).append_content(chapter["content"])
        return md.save(filename)

    def save_word(self, filename: str = None):
        wg = WordGenerator(self.config)
        for chapter in self.chapters:
            if chapter["content"]:
                wg.add_heading1(chapter["title"]).add_paragraph(chapter["content"])
        return wg.save(filename)

    def save_pdf(self, filename: str = None):
        pg = PDFGenerator(self.config)
        for chapter in self.chapters:
            if chapter["content"]:
                pg.add_heading1(chapter["title"]).add_paragraph(chapter["content"])
        return pg.save(filename)

    def generate(self):
        self.generate_all()
        outputs = []
        if 'markdown' in self.config.output.formats:
            outputs.append(self.save_markdown())
        if 'word' in self.config.output.formats:
            outputs.append(self.save_word())
        if 'pdf' in self.config.output.formats:
            outputs.append(self.save_pdf())
        return outputs
