"""Text wrapping and box model utilities for SVG layout."""
import re

# Approximate character widths as fraction of font-size (Inter proportional font)
_WIDE = set('mwMWÀÁÂÃÄÅÆŒ')
_NARROW = set('ilIjf!|:;.,\'"()')

def char_width(c: str, font_size: float) -> float:
    if c in _WIDE:
        return font_size * 0.72
    if c in _NARROW:
        return font_size * 0.32
    if c == ' ':
        return font_size * 0.28
    return font_size * 0.55


def text_width(text: str, font_size: float) -> float:
    return sum(char_width(c, font_size) for c in text)


def wrap_text(text: str, max_width: float, font_size: float) -> list[str]:
    """Split text into lines that fit within max_width pixels."""
    lines = []
    for paragraph in text.split('\n'):
        words = paragraph.split(' ')
        current = ''
        for word in words:
            probe = (current + ' ' + word).strip()
            if text_width(probe, font_size) <= max_width:
                current = probe
            else:
                if current:
                    lines.append(current)
                # If single word is too long, force-break it
                if text_width(word, font_size) > max_width:
                    chunk = ''
                    for c in word:
                        if text_width(chunk + c, font_size) > max_width:
                            lines.append(chunk)
                            chunk = c
                        else:
                            chunk += c
                    current = chunk
                else:
                    current = word
        if current:
            lines.append(current)
        if not paragraph.strip():
            lines.append('')
    return lines


def line_height(font_size: float, factor: float = 1.55) -> float:
    return font_size * factor


def block_height(text: str, max_width: float, font_size: float, lh_factor: float = 1.55) -> float:
    lines = wrap_text(text, max_width, font_size)
    return len(lines) * line_height(font_size, lh_factor)


# SVG text rendering helpers
def svg_text_block(
    text: str,
    x: float,
    y: float,
    max_width: float,
    font_size: float,
    fill: str,
    font_family: str = 'Inter, system-ui, sans-serif',
    font_weight: str = 'normal',
    lh_factor: float = 1.55,
    opacity: float = 1.0,
    letter_spacing: float = 0,
) -> tuple[str, float]:
    """Render wrapped text as SVG tspan elements. Returns (svg_str, final_y)."""
    lines = wrap_text(text, max_width, font_size)
    lh = line_height(font_size, lh_factor)
    parts = [
        f'<text x="{x}" y="{y}" font-size="{font_size}" fill="{fill}" '
        f'font-family="{font_family}" font-weight="{font_weight}" '
        f'opacity="{opacity}" letter-spacing="{letter_spacing}">'
    ]
    for i, line in enumerate(lines):
        dy = '0' if i == 0 else f'{lh:.1f}'
        safe = _escape(line)
        parts.append(f'  <tspan x="{x}" dy="{dy}">{safe}</tspan>')
    parts.append('</text>')
    final_y = y + (len(lines) - 1) * lh
    return '\n'.join(parts), final_y


def _escape(text: str) -> str:
    return (text.replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))
