"""Share interface resources with CSV exports; never translate user-entered fields."""
import json
from functools import lru_cache
from pathlib import Path

@lru_cache(maxsize=2)
def translator(language):
    folder = Path(__file__).resolve().parents[2] / 'frontend' / 'src' / 'locales'
    english = json.loads((folder / 'en.json').read_text(encoding='utf-8'))
    translated = json.loads((folder / f'{language}.json').read_text(encoding='utf-8'))
    lookup = {value.strip(): translated.get(key, value) for key, value in english.items()}
    return lambda value: lookup.get(str(value).strip(), str(value)) if value is not None else ''
