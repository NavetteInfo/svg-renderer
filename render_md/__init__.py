from .parser import parse_document
from .templates import get_template_class, TEMPLATE_MAP

_font_style_cache: str | None = None


def render(md_text: str, template_id: str = None, theme: str = None,
           seed: int = 0, embed_fonts: bool = False) -> str:
    doc = parse_document(md_text)
    if theme:
        doc['theme'] = theme
    cls = get_template_class(template_id, doc['theme'], seed)
    svg = cls(doc).render()
    if embed_fonts:
        svg = _inject_fonts(svg)
    return svg


def _inject_fonts(svg: str) -> str:
    global _font_style_cache
    if _font_style_cache is None:
        from .fonts import build_font_style
        _font_style_cache = build_font_style()
    if not _font_style_cache:
        return svg
    # Find the <svg ...> opening tag (skip <?xml ...?> declaration)
    svg_tag_start = svg.index('<svg')
    insert_at = svg.index('>', svg_tag_start) + 1
    # Wrap CSS in CDATA so it's valid XML
    cdata_style = _font_style_cache.replace(
        '<style>', '<style><![CDATA['
    ).replace('</style>', ']]></style>')
    return svg[:insert_at] + cdata_style + svg[insert_at:]


def render_file(path: str, output: str = None, template_id: str = None,
                theme: str = None, seed: int = 0, embed_fonts: bool = False) -> str:
    with open(path, encoding='utf-8') as f:
        text = f.read()
    svg = render(text, template_id=template_id, theme=theme, seed=seed,
                 embed_fonts=embed_fonts)
    if output is None:
        output = path.rsplit('.', 1)[0] + '.svg'
    with open(output, 'w', encoding='utf-8') as f:
        f.write(svg)
    return output
