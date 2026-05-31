"""Snapshot and integration tests for render-md."""
import os
import xml.etree.ElementTree as ET
import pytest
from pathlib import Path

from render_md import render, render_file
from render_md.parser import parse_document, detect_theme
from render_md.templates import TEMPLATE_MAP, get_template_class
from render_md.layout import wrap_text, text_width

EXAMPLES = Path(__file__).parent.parent / 'examples'

# ── Fixtures ─────────────────────────────────────────────────────────────────

CYBER_MD = """---
title: "Test Cybersécurité"
theme: cyber
level: debutant
tags: [pentest, nmap]
author: Test
date: 2026-01-01
---

# Test Cybersécurité

## Introduction

Paragraphe de test avec du **gras** et du `code inline`.

```python
import nmap
scanner = nmap.PortScanner()
```

> Attention : usage éthique uniquement.

- Point un
- Point deux
- Point trois

| Colonne A | Colonne B |
|---|---|
| Valeur 1 | Valeur 2 |
"""

RESEAU_MD = """---
title: "Test Réseau TCP/IP"
theme: reseau
level: intermediaire
tags: [tcp, ip, protocoles]
author: Test
date: 2026-01-01
---

# Test Réseau TCP/IP

## Couche Transport

Le protocole TCP garantit la livraison ordonnée des paquets.

## Couche Internet

L'adresse IP identifie chaque machine sur le réseau.

## Couche Accès

Ethernet et Wi-Fi opèrent à ce niveau.
"""

CODE_MD = """---
title: "Test Python"
theme: code
level: avance
tags: [python, async, typing]
author: Test
date: 2026-01-01
---

# Test Python

## Fonctions asynchrones

```python
import asyncio

async def fetch(url: str) -> str:
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            return await resp.text()
```

## Typing

```python
from typing import TypeVar, Generic

T = TypeVar('T')

class Stack(Generic[T]):
    def __init__(self) -> None:
        self._items: list[T] = []
```
"""


# ── Parser tests ──────────────────────────────────────────────────────────────

class TestParser:
    def test_frontmatter_extraction(self):
        doc = parse_document(CYBER_MD)
        assert doc['title'] == 'Test Cybersécurité'
        assert doc['theme'] == 'cyber'
        assert doc['level'] == 'debutant'
        assert 'pentest' in doc['tags']

    def test_block_types_present(self):
        doc = parse_document(CYBER_MD)
        types = [b['type'] for b in doc['blocks']]
        assert 'heading' in types
        assert 'paragraph' in types
        assert 'code' in types
        assert 'blockquote' in types
        assert 'list' in types
        assert 'table' in types

    def test_theme_detection_cyber(self):
        assert detect_theme('nmap scan', 'pentest kali exploit') == 'cyber'

    def test_theme_detection_reseau(self):
        assert detect_theme('tcp/ip', 'routeur vlan switch') == 'reseau'

    def test_theme_detection_code(self):
        assert detect_theme('python', 'fonction classe variable') == 'code'

    def test_theme_detection_ia(self):
        assert detect_theme('LLM', 'machine learning neural réseau') == 'ia'

    def test_theme_detection_geek(self):
        assert detect_theme('geek', 'linux terminal vim nerd') == 'geek'

    def test_theme_detection_travail(self):
        assert detect_theme('productivité', 'agile scrum kanban équipe') == 'travail'

    def test_theme_detection_sante(self):
        assert detect_theme('santé', 'nutrition sommeil stress burnout') == 'sante'

    def test_frontmatter_theme_overrides_detection(self):
        md = '---\ntheme: sante\n---\n# Cybersécurité nmap pentest'
        doc = parse_document(md)
        assert doc['theme'] == 'sante'

    def test_empty_document(self):
        doc = parse_document('')
        assert doc['blocks'] == []
        assert doc['title'] == ''

    def test_no_frontmatter(self):
        doc = parse_document('# Titre simple\n\nContenu.')
        assert doc['title'] == 'Titre simple'
        assert len(doc['blocks']) >= 2


# ── Layout tests ──────────────────────────────────────────────────────────────

class TestLayout:
    def test_wrap_text_basic(self):
        lines = wrap_text('Hello world foo bar', 80, 14)
        assert len(lines) >= 1
        for line in lines:
            assert text_width(line, 14) <= 80 + 14  # small tolerance

    def test_wrap_text_single_word_fits(self):
        lines = wrap_text('Hello', 400, 14)
        assert lines == ['Hello']

    def test_wrap_empty(self):
        lines = wrap_text('', 400, 14)
        assert lines == ['']

    def test_text_width_positive(self):
        assert text_width('Hello', 14) > 0
        assert text_width('Hello', 14) > text_width('Hi', 14)

    def test_wrap_preserves_content(self):
        original = 'The quick brown fox jumps over the lazy dog'
        lines = wrap_text(original, 150, 14)
        reconstructed = ' '.join(lines).strip()
        assert reconstructed == original


# ── Template rotation tests ───────────────────────────────────────────────────

class TestTemplateRotation:
    def test_all_templates_registered(self):
        assert len(TEMPLATE_MAP) == 12
        for i in range(1, 13):
            tpl_id = f'TPL-{i:02d}'
            assert tpl_id in TEMPLATE_MAP, f'{tpl_id} missing from TEMPLATE_MAP'

    def test_seed_changes_template(self):
        cls0 = get_template_class(None, 'cyber', 0)
        cls1 = get_template_class(None, 'cyber', 1)
        # Different seeds should produce different templates (at least sometimes)
        # With 4 options in rotation, seed 0 and 1 must differ
        assert cls0 != cls1

    def test_explicit_template_overrides_rotation(self):
        cls = get_template_class('TPL-05', 'cyber', 0)
        assert cls == TEMPLATE_MAP['TPL-05']

    def test_unknown_theme_falls_back(self):
        cls = get_template_class(None, 'unknown_theme', 0)
        assert cls in TEMPLATE_MAP.values()


# ── SVG generation tests ──────────────────────────────────────────────────────

class TestSVGGeneration:
    def _assert_valid_svg(self, svg: str):
        assert svg.startswith('<?xml')
        root = ET.fromstring(svg.split('\n', 1)[1])  # skip xml declaration
        assert root.tag == '{http://www.w3.org/2000/svg}svg'
        assert int(root.get('width', 0)) == 1200
        assert int(root.get('height', 0)) == 850

    def _assert_contains(self, svg: str, *strings):
        for s in strings:
            assert s in svg, f'Expected "{s}" in SVG output'

    def test_render_cyber_tpl01(self):
        svg = render(CYBER_MD, template_id='TPL-01')
        self._assert_valid_svg(svg)
        self._assert_contains(svg, 'navetteinfo.fr', 'Test Cybersécurité')

    def test_render_reseau_tpl07(self):
        svg = render(RESEAU_MD, template_id='TPL-07')
        self._assert_valid_svg(svg)
        self._assert_contains(svg, 'navetteinfo.fr', 'TCP')

    def test_render_code_tpl04(self):
        svg = render(CODE_MD, template_id='TPL-04')
        self._assert_valid_svg(svg)
        self._assert_contains(svg, 'navetteinfo.fr', 'JetBrains Mono')

    @pytest.mark.parametrize('tpl_id', sorted(TEMPLATE_MAP.keys()))
    def test_all_templates_with_cyber(self, tpl_id):
        svg = render(CYBER_MD, template_id=tpl_id)
        self._assert_valid_svg(svg)
        assert len(svg) > 2000, f'{tpl_id} produced suspiciously small output'

    @pytest.mark.parametrize('tpl_id', sorted(TEMPLATE_MAP.keys()))
    def test_all_templates_with_reseau(self, tpl_id):
        svg = render(RESEAU_MD, template_id=tpl_id)
        self._assert_valid_svg(svg)

    @pytest.mark.parametrize('tpl_id', sorted(TEMPLATE_MAP.keys()))
    def test_all_templates_with_code(self, tpl_id):
        svg = render(CODE_MD, template_id=tpl_id)
        self._assert_valid_svg(svg)

    def test_theme_override(self):
        # Force cyber theme on reseau content
        svg = render(RESEAU_MD, theme='cyber', template_id='TPL-01')
        self._assert_valid_svg(svg)
        # Cyber template uses dark accent colors
        assert '#FF1744' in svg or '#ff1744' in svg.lower()

    def test_seed_produces_valid_svg(self):
        for seed in range(4):
            svg = render(CYBER_MD, seed=seed)
            self._assert_valid_svg(svg)

    def test_svg_no_external_resources(self):
        svg = render(CODE_MD, template_id='TPL-04')
        # Should not contain external resource references (xlink:href, url() with http)
        # The xmlns="http://..." attribute is OK; reject actual http: resource loads
        import re
        bad_refs = re.findall(r'(?:xlink:href|url\()\s*["\']?https?://', svg)
        assert not bad_refs, f'External resource refs found: {bad_refs}'

    def test_example_files_render(self):
        """Integration test: render all example files."""
        md_files = list(EXAMPLES.glob('*.md'))
        assert len(md_files) >= 3, 'Expected at least 3 example .md files'
        for md_path in md_files:
            text = md_path.read_text(encoding='utf-8')
            svg = render(text)
            self._assert_valid_svg(svg)

    def test_minimal_document(self):
        svg = render('# Hello')
        self._assert_valid_svg(svg)

    def test_special_chars_escaped(self):
        md = '# <Test> & "quotes"\n\nContent with <b>tags</b> & ampersand.'
        svg = render(md)
        # Raw HTML tags must be escaped — never appear as literal SVG tags
        assert '<b>' not in svg
        # Ampersands in text must be entity-encoded
        assert '&amp;' in svg or '&' not in svg.split('<svg')[1].split('</svg>')[0].replace('&amp;', '').replace('&lt;', '').replace('&gt;', '').replace('&quot;', '')

    def test_code_syntax_highlighting(self):
        svg = render(CODE_MD, template_id='TPL-04')
        # Pygments tokens produce colored text elements
        assert '#50FA7B' in svg or '#FF79C6' in svg  # dracula-like colors


# ── File I/O tests ────────────────────────────────────────────────────────────

class TestFileIO:
    def test_render_file_creates_svg(self, tmp_path):
        md_path = tmp_path / 'test.md'
        md_path.write_text(CYBER_MD, encoding='utf-8')
        out = render_file(str(md_path))
        assert out == str(tmp_path / 'test.svg')
        assert Path(out).exists()
        assert Path(out).stat().st_size > 5000

    def test_render_file_custom_output(self, tmp_path):
        md_path = tmp_path / 'test.md'
        svg_path = tmp_path / 'custom.svg'
        md_path.write_text(RESEAU_MD, encoding='utf-8')
        out = render_file(str(md_path), output=str(svg_path))
        assert out == str(svg_path)
        assert svg_path.exists()

    def test_render_file_size_reasonable(self, tmp_path):
        md_path = tmp_path / 'test.md'
        md_path.write_text(CODE_MD, encoding='utf-8')
        out = render_file(str(md_path))
        size = Path(out).stat().st_size
        # Between 5KB and 2MB
        assert 5_000 < size < 2_000_000, f'Unexpected SVG size: {size}'
