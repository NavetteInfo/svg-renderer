"""Low-level SVG element builders."""
from .layout import _escape


def rect(x, y, w, h, fill, rx=0, opacity=1.0, stroke=None, stroke_width=1) -> str:
    s = f'stroke="{stroke}" stroke-width="{stroke_width}"' if stroke else ''
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
            f'fill="{fill}" rx="{rx}" opacity="{opacity}" {s}/>')


def line(x1, y1, x2, y2, stroke, stroke_width=1, opacity=1.0) -> str:
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{stroke}" stroke-width="{stroke_width}" opacity="{opacity}"/>')


def text(content, x, y, font_size, fill, font_family='Inter, system-ui, sans-serif',
         font_weight='normal', anchor='start', opacity=1.0, letter_spacing=0) -> str:
    safe = _escape(str(content))
    return (f'<text x="{x}" y="{y}" font-size="{font_size}" fill="{fill}" '
            f'font-family="{font_family}" font-weight="{font_weight}" '
            f'text-anchor="{anchor}" opacity="{opacity}" '
            f'letter-spacing="{letter_spacing}">{safe}</text>')


def circle(cx, cy, r, fill, opacity=1.0) -> str:
    return f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" opacity="{opacity}"/>'


def group(content: str, transform: str = '', clip_path: str = '', opacity: float = 1.0) -> str:
    attrs = []
    if transform:
        attrs.append(f'transform="{transform}"')
    if clip_path:
        attrs.append(f'clip-path="{clip_path}"')
    if opacity != 1.0:
        attrs.append(f'opacity="{opacity}"')
    attr_str = ' '.join(attrs)
    return f'<g {attr_str}>{content}</g>'


def defs(content: str) -> str:
    return f'<defs>{content}</defs>'


def linear_gradient(gid: str, x1: str, y1: str, x2: str, y2: str,
                    stops: list[tuple[str, str, float]]) -> str:
    """stops: list of (offset%, color, opacity)"""
    stop_tags = ''.join(
        f'<stop offset="{off}" stop-color="{color}" stop-opacity="{op}"/>'
        for off, color, op in stops
    )
    return (f'<linearGradient id="{gid}" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'gradientUnits="objectBoundingBox">{stop_tags}</linearGradient>')


def clip_path(cpid: str, shape: str) -> str:
    return f'<clipPath id="{cpid}">{shape}</clipPath>'


def svg_root(width: int, height: int, content: str, defs_content: str = '') -> str:
    defs_tag = f'<defs>{defs_content}</defs>' if defs_content else ''
    return (f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
            f'{defs_tag}{content}</svg>')


def badge(label: str, x: float, y: float, bg: str, fg: str,
          font_size: float = 11, padding_x: float = 8, padding_y: float = 4,
          rx: float = 4) -> tuple[str, float]:
    """Returns (svg, width)."""
    from .layout import text_width
    w = text_width(label, font_size) + padding_x * 2
    h = font_size + padding_y * 2
    r = rect(x, y - h + padding_y, w, h, bg, rx=rx)
    t = text(label, x + padding_x, y, font_size, fg, font_weight='600')
    return r + t, w
