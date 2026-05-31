"""Vitrine locale render-md — galerie + éditeur live."""
from flask import Flask, render_template, request, jsonify
import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from render_md import render
from render_md.templates import TEMPLATE_MAP
from render_md.gallery import _DESCRIPTIONS, _THEME_FOR_TPL, _render_preview, _svg_to_data_uri

app = Flask(__name__)

TEMPLATES = sorted(TEMPLATE_MAP.keys())
THEMES = ['cyber', 'ia', 'code', 'reseau', 'geek', 'travail', 'sante']

_SAMPLE_MD = """\
---
title: Exemple NavetteInfo
theme: cyber
tags: [demo, svg]
author: NavetteInfo
---

# Bienvenue dans render-md

## Fonctionnalités

- 12 **templates** SVG prêts à l'emploi
- 7 **thèmes** (cyber, code, réseau…)
- Export haute qualité pour réseaux sociaux

## Exemple de code

```python
from render_md import render

svg = render(md_text, template_id='TPL-01', theme='cyber')
with open('output.svg', 'w') as f:
    f.write(svg)
```

> Colle ton Markdown à gauche, choisis un template et un thème, puis clique **Rendre** !
"""


@app.route('/')
def index():
    previews = []
    for tpl_id in TEMPLATES:
        name, desc, themes_str = _DESCRIPTIONS.get(tpl_id, (tpl_id, '', ''))
        try:
            svg = _render_preview(tpl_id)
            data_uri = _svg_to_data_uri(svg)
        except Exception as e:
            data_uri = ''
            desc = f'Erreur : {e}'
        previews.append({
            'id': tpl_id, 'name': name, 'desc': desc,
            'themes': themes_str, 'data_uri': data_uri,
        })
    return render_template('index.html',
                           previews=previews,
                           templates=TEMPLATES,
                           themes=THEMES,
                           sample_md=_SAMPLE_MD)


@app.route('/api/render', methods=['POST'])
def api_render():
    data = request.get_json(force=True)
    md_text = data.get('md', '')
    template_id = data.get('template') or None
    theme = data.get('theme') or None
    seed = int(data.get('seed', 0))
    if not md_text.strip():
        return jsonify({'error': 'Markdown vide'}), 400
    try:
        svg = render(md_text, template_id=template_id, theme=theme, seed=seed)
        return jsonify({'svg': svg})
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app.run(host='0.0.0.0', port=port, debug=False)
