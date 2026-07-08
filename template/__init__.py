from pathlib import Path


class TemplateManager:
    def __init__(self, template_path: Path):
        self.template_path = template_path

    def load_template(self, template_name: str) -> str:
        template_file = self.template_path / template_name
        if template_file.exists():
            with open(template_file, 'r', encoding='utf-8') as f:
                return f.read()
        return ""

    def list_templates(self):
        return [f.name for f in self.template_path.glob('*.md')]
