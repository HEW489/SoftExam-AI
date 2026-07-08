from pathlib import Path


class MarkdownGenerator:
    def __init__(self, config):
        self.config = config
        self.output_dir = Path(config.output.directory)
        self.book_title = config.book.title
        self.book_author = config.book.author
        self.book_version = config.book.version
        self.chapters = []
        self.current_chapter = None

    def create_chapter(self, title: str):
        chapter = {"title": title, "content": []}
        self.chapters.append(chapter)
        self.current_chapter = chapter
        return self

    def append_content(self, content: str):
        if self.current_chapter:
            self.current_chapter["content"].append(content)
        return self

    def save(self, filename: str = None):
        if filename is None:
            filename = f"{self.book_title}.md"

        output_path = self.output_dir / filename
        output_path.parent.mkdir(parents=True, exist_ok=True)

        lines = []
        lines.append(f"# {self.book_title}")
        lines.append("")
        lines.append(f"**作者**: {self.book_author}")
        lines.append(f"**版本**: {self.book_version}")
        lines.append("")
        lines.append("---")
        lines.append("")

        for chapter in self.chapters:
            lines.append(f"## {chapter['title']}")
            lines.append("")
            for content in chapter["content"]:
                lines.append(content)
                lines.append("")
            lines.append("")

        with open(output_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

        return output_path
