from pathlib import Path

PROMPT_DIR = Path(__file__).parent


def load_prompt(name: str) -> str:
    if not name.endswith('.md'):
        name = f"{name}.md"
    prompt_file = PROMPT_DIR / name
    if prompt_file.exists():
        with open(prompt_file, 'r', encoding='utf-8') as f:
            return f.read()
    return ""
