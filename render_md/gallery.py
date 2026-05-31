"""HTML gallery generator — visual preview of all 12 templates."""
import os
import base64
from pathlib import Path

from .templates import TEMPLATE_MAP, THEME_ROTATIONS
from . import render

_DESCRIPTIONS = {
    'TPL-01': ('Hero Dark', 'Bannière dramatique pleine largeur', 'cyber, ia'),
    'TPL-02': ('2 Colonnes Light', 'Layout académique double colonne', 'reseau, travail'),
    'TPL-03': ('Magazine Gradient', 'Hero bold + 2 cols + sidebar', 'ia, sante'),
    'TPL-04': ('Terminal', 'Code-first avec TOC latéral', 'code, geek'),
    'TPL-05': ('Cheatsheet Dense', 'Grille de cartes haute densité', 'code, geek'),
    'TPL-06': ('Infographie', 'Étapes numérotées avec icônes', 'sante, travail'),
    'TPL-07': ('Sidebar Light', 'Panneau coloré + corps structuré', 'reseau, travail'),
    'TPL-08': ('Rétro Neon', 'Pixel grid, scanlines, ASCII', 'geek, cyber'),
    'TPL-09': ('Rapport Pro', 'Document formel avec numéros de section', 'cyber, travail'),
    'TPL-10': ('Timeline', 'Chronologie horizontale + cartes', 'ia, reseau'),
    'TPL-11': ('Cards Grid', 'Cartes flottantes masonry', 'ia, code'),
    'TPL-12': ('Blueprint', 'Grille technique navy, style plan', 'reseau'),
}

_SAMPLE_MD = {
    'cyber': """---
title: Introduction à la Cybersécurité
theme: cyber
level: debutant
tags: [sécurité, hacking, pentest]
author: NavetteInfo
date: 2026-05-30
---

# Introduction à la Cybersécurité

## Les fondamentaux

La cybersécurité protège les systèmes et données contre les attaques.

```bash
nmap -sV 192.168.1.0/24
```

## Types d'attaques

- Phishing et ingénierie sociale
- Injection SQL et XSS
- Ransomware et malware

> Toujours tester sur des environnements autorisés uniquement.
""",
    'code': """---
title: Python Avancé — Décorateurs et Générateurs
theme: code
level: intermediaire
tags: [python, décorateurs, générateurs, async]
author: NavetteInfo
date: 2026-05-30
---

# Python Avancé

## Décorateurs

```python
def timer(func):
    import time
    def wrapper(*args, **kwargs):
        t0 = time.time()
        result = func(*args, **kwargs)
        print(f'{func.__name__}: {time.time()-t0:.3f}s')
        return result
    return wrapper
```

## Générateurs

```python
def fibonacci():
    a, b = 0, 1
    while True:
        yield a
        a, b = b, a + b
```
""",
    'reseau': """---
title: Architecture Réseau — VLANs et Routage
theme: reseau
level: intermediaire
tags: [vlan, routage, switch, réseau]
author: NavetteInfo
date: 2026-05-30
---

# Architecture Réseau

## Les VLANs

Un VLAN segmente logiquement un réseau physique.

| VLAN | Nom | Plage IP |
|---|---|---|
| 10 | PROD | 10.0.10.0/24 |
| 20 | DEV | 10.0.20.0/24 |
| 99 | MGMT | 10.0.99.0/24 |

## Configuration Switch

```bash
switch(config)# vlan 10
switch(config-vlan)# name PROD
switch(config)# interface gi0/1
switch(config-if)# switchport mode access
switch(config-if)# switchport access vlan 10
```
""",
}

_THEME_FOR_TPL = {
    'TPL-01': 'cyber', 'TPL-02': 'reseau', 'TPL-03': 'code',
    'TPL-04': 'code',  'TPL-05': 'code',   'TPL-06': 'reseau',
    'TPL-07': 'reseau','TPL-08': 'cyber',  'TPL-09': 'cyber',
    'TPL-10': 'reseau','TPL-11': 'code',   'TPL-12': 'reseau',
}


def _render_preview(tpl_id: str) -> str:
    theme = _THEME_FOR_TPL.get(tpl_id, 'code')
    md = _SAMPLE_MD.get(theme, _SAMPLE_MD['code'])
    return render(md, template_id=tpl_id)


def _svg_to_data_uri(svg: str) -> str:
    b64 = base64.b64encode(svg.encode('utf-8')).decode('ascii')
    return f'data:image/svg+xml;base64,{b64}'


def generate_gallery(output_path: str = 'gallery.html') -> str:
    cards = []
    for tpl_id in sorted(TEMPLATE_MAP.keys()):
        name, desc, themes = _DESCRIPTIONS.get(tpl_id, (tpl_id, '', ''))
        try:
            svg = _render_preview(tpl_id)
            data_uri = _svg_to_data_uri(svg)
            img_tag = (f'<img src="{data_uri}" alt="{tpl_id}" '
                       f'style="width:100%;height:auto;border-radius:6px;'
                       f'display:block;border:1px solid #333"/>')
        except Exception as e:
            img_tag = f'<div class="err">Error: {e}</div>'

        cards.append(f"""
  <div class="card">
    <div class="preview">{img_tag}</div>
    <div class="meta">
      <span class="tpl-id">{tpl_id}</span>
      <strong>{name}</strong>
      <p>{desc}</p>
      <div class="themes">{themes}</div>
    </div>
  </div>""")

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NavetteInfo — Galerie des Templates SVG</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    font-family: Inter, system-ui, sans-serif;
    background: #0e1117; color: #cdd6f4;
    min-height: 100vh;
  }}
  header {{
    background: linear-gradient(135deg,#7c3aed,#06b6d4);
    padding: 32px 48px; color: white;
  }}
  header h1 {{ font-size: 2rem; font-weight: 900; letter-spacing: -1px; }}
  header p {{ opacity: .75; margin-top: 8px; font-size: .95rem; }}
  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
    gap: 20px; padding: 32px 48px;
  }}
  .card {{
    background: #1e1e2e; border-radius: 12px;
    border: 1px solid #2a2a3e; overflow: hidden;
    transition: transform .2s, box-shadow .2s;
  }}
  .card:hover {{ transform: translateY(-4px); box-shadow: 0 12px 40px #7c3aed30; }}
  .preview {{
    background: #11111b; padding: 8px;
    border-bottom: 1px solid #2a2a3e;
    min-height: 200px; display: flex; align-items: center;
  }}
  .meta {{ padding: 16px; }}
  .tpl-id {{
    font-size: 10px; font-weight: 700; letter-spacing: 2px;
    color: #7c3aed; text-transform: uppercase; display: block;
    margin-bottom: 4px;
  }}
  .meta strong {{ font-size: 1rem; color: #cdd6f4; display: block; }}
  .meta p {{ font-size: .82rem; color: #6c7086; margin: 6px 0; line-height: 1.5; }}
  .themes {{
    font-size: .78rem; color: #a78bfa;
    background: #7c3aed15; padding: 4px 8px; border-radius: 4px;
    display: inline-block;
  }}
  .err {{ color: #ff5555; font-size:.8rem; padding:16px; }}
  footer {{
    text-align: center; padding: 24px; color: #45475a; font-size: .85rem;
    border-top: 1px solid #2a2a3e;
  }}
</style>
</head>
<body>
<header>
  <h1>NavetteInfo — Galerie des Templates</h1>
  <p>12 templates SVG pour le rendu de tutoriels Markdown · render-md v0.2.0</p>
</header>
<div class="grid">{"".join(cards)}
</div>
<footer>navetteinfo.fr · render-md · Phase 2 complète — 12 templates, 7 thèmes</footer>
</body>
</html>"""

    Path(output_path).write_text(html, encoding='utf-8')
    return output_path
