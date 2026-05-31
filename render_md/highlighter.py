"""Syntax highlighting for code blocks using Pygments."""
from pygments import highlight
from pygments.lexers import get_lexer_by_name, TextLexer
from pygments.token import Token
from pygments.util import ClassNotFound

from .layout import _escape, line_height, char_width

# Token color maps per theme style
_DARK_COLORS = {
    Token.Keyword: '#FF79C6',
    Token.Keyword.Constant: '#BD93F9',
    Token.Keyword.Declaration: '#FF79C6',
    Token.Keyword.Type: '#8BE9FD',
    Token.Name.Builtin: '#8BE9FD',
    Token.Name.Function: '#50FA7B',
    Token.Name.Class: '#8BE9FD',
    Token.Name.Decorator: '#FFB86C',
    Token.Name.Exception: '#FF5555',
    Token.String: '#F1FA8C',
    Token.String.Doc: '#6272A4',
    Token.Number: '#BD93F9',
    Token.Number.Integer: '#BD93F9',
    Token.Number.Float: '#BD93F9',
    Token.Comment: '#6272A4',
    Token.Comment.Single: '#6272A4',
    Token.Comment.Multiline: '#6272A4',
    Token.Operator: '#FF79C6',
    Token.Punctuation: '#F8F8F2',
    Token.Name: '#F8F8F2',
    Token.Literal: '#F1FA8C',
    Token: '#F8F8F2',
}

_TERMINAL_COLORS = {
    Token.Keyword: '#00FF41',
    Token.Name.Builtin: '#00CC33',
    Token.Name.Function: '#39FF14',
    Token.String: '#CCFF00',
    Token.Number: '#00FFAA',
    Token.Comment: '#006600',
    Token.Operator: '#00FF41',
    Token: '#AAFFAA',
}

_LIGHT_COLORS = {
    Token.Keyword: '#AF00DB',
    Token.Keyword.Declaration: '#0000FF',
    Token.Name.Builtin: '#001080',
    Token.Name.Function: '#795E26',
    Token.Name.Class: '#267F99',
    Token.Name.Decorator: '#AF00DB',
    Token.String: '#A31515',
    Token.Number: '#098658',
    Token.Comment: '#6A737D',
    Token.Operator: '#000000',
    Token: '#1E1E1E',
}


def _best_color(token_type, color_map: dict) -> str:
    t = token_type
    while t:
        if t in color_map:
            return color_map[t]
        t = t.parent
    return color_map.get(Token, '#F8F8F2')


def _tokenize(code: str, lang: str):
    try:
        lexer = get_lexer_by_name(lang, stripall=False)
    except ClassNotFound:
        lexer = TextLexer()
    tokens = list(lexer.get_tokens(code))
    return tokens


def render_code_svg(
    code: str,
    lang: str,
    x: float,
    y: float,
    width: float,
    font_size: float = 13,
    theme_style: str = 'dark',  # 'dark' | 'terminal' | 'light'
    padding: float = 14,
    bg_color: str = '#11111B',
    border_color: str = '#333355',
) -> tuple[str, float]:
    """Render code block as SVG. Returns (svg_str, height_used)."""
    color_map = {
        'dark': _DARK_COLORS,
        'terminal': _TERMINAL_COLORS,
        'light': _LIGHT_COLORS,
    }.get(theme_style, _DARK_COLORS)

    mono_font = 'JetBrains Mono, Fira Code, Cascadia Code, Consolas, monospace'
    char_w = font_size * 0.608  # monospace fixed width
    lh = line_height(font_size, 1.6)
    max_chars = max(1, int((width - padding * 2) / char_w))

    tokens = _tokenize(code, lang if lang else 'text')

    # Build line groups: list of [(token_type, text), ...]
    lines: list[list[tuple]] = [[]]
    for ttype, value in tokens:
        parts = value.split('\n')
        for i, part in enumerate(parts):
            if part:
                lines[-1].append((ttype, part))
            if i < len(parts) - 1:
                lines.append([])
    # Remove trailing empty line
    if lines and not lines[-1]:
        lines.pop()

    total_lines = len(lines)
    block_h = total_lines * lh + padding * 2 + (28 if lang else 0)

    svgs = []
    # Background
    svgs.append(f'<rect x="{x}" y="{y}" width="{width}" height="{block_h}" '
                f'fill="{bg_color}" rx="8" stroke="{border_color}" stroke-width="1"/>')

    # Language badge
    cur_y = y + padding
    if lang:
        svgs.append(f'<text x="{x + padding}" y="{cur_y + 10}" '
                    f'font-size="11" fill="{border_color}" '
                    f'font-family="{mono_font}" font-weight="700" '
                    f'text-transform="uppercase" letter-spacing="1">{_escape(lang.upper())}</text>')
        # Separator line
        sep_y = cur_y + 18
        svgs.append(f'<line x1="{x}" y1="{sep_y}" x2="{x + width}" y2="{sep_y}" '
                    f'stroke="{border_color}" stroke-width="0.5"/>')
        cur_y = sep_y + padding

    # Code lines
    for line_tokens in lines:
        tx = x + padding
        for ttype, value in line_tokens:
            color = _best_color(ttype, color_map)
            safe = _escape(value)
            char_count = len(value)
            w = char_count * char_w
            svgs.append(f'<text x="{tx}" y="{cur_y + font_size}" '
                        f'font-size="{font_size}" fill="{color}" '
                        f'font-family="{mono_font}">{safe}</text>')
            tx += w
        cur_y += lh

    return '\n'.join(svgs), block_h
