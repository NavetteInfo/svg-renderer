"""Renders individual Markdown blocks to SVG, used by all templates."""
from ..layout import wrap_text, line_height, svg_text_block, text_width, _escape
from ..svg_utils import rect, line as svg_line, text as svg_text, badge
from ..highlighter import render_code_svg
from ..theme import Palette, icon_svg_inline, THEME_ICONS


class BlockRenderer:
    def __init__(self, palette: Palette, theme: str, body_font_size: float = 15):
        self.p = palette
        self.theme = theme
        self.fs = body_font_size
        self.mono = 'JetBrains Mono, Fira Code, Consolas, monospace'
        self.sans = 'Inter, system-ui, -apple-system, sans-serif'
        self.code_style = 'terminal' if theme == 'geek' else ('light' if not palette.dark else 'dark')

    def render_block(self, block: dict, x: float, y: float, width: float) -> tuple[str, float]:
        """Render a block and return (svg, height_used). y is the top of the block."""
        btype = block['type']
        if btype == 'heading':
            return self._heading(block, x, y, width)
        elif btype == 'paragraph':
            return self._paragraph(block, x, y, width)
        elif btype == 'code':
            return self._code(block, x, y, width)
        elif btype == 'blockquote':
            return self._blockquote(block, x, y, width)
        elif btype == 'list':
            return self._list(block, x, y, width)
        elif btype == 'table':
            return self._table(block, x, y, width)
        elif btype == 'hr':
            return self._hr(x, y, width)
        return '', 0

    # ── Heading ───────────────────────────────────────────────────────────────

    def _heading(self, block, x, y, width) -> tuple[str, float]:
        level = block['level']
        raw_text = block['text']
        svgs = []

        if level == 1:
            fs = 34
            color = self.p.heading
            weight = '800'
            top_pad = 8
            bot_pad = 20
            # Accent line below
            lines = wrap_text(raw_text, width, fs)
            lh = line_height(fs, 1.2)
            txt_h = len(lines) * lh
            svg_t, _ = svg_text_block(raw_text, x, y + top_pad + fs, width, fs,
                                      color, self.sans, weight, lh_factor=1.2,
                                      letter_spacing=-0.5)
            svgs.append(svg_t)
            acc_y = y + top_pad + txt_h + 10
            svgs.append(f'<rect x="{x}" y="{acc_y}" width="60" height="4" '
                        f'fill="{self.p.accent}" rx="2"/>')
            total_h = top_pad + txt_h + 14 + bot_pad
            return '\n'.join(svgs), total_h

        elif level == 2:
            fs = 22
            color = self.p.accent
            weight = '700'
            top_pad = 24
            bot_pad = 10
            icon_name = THEME_ICONS.get(self.theme, 'info')
            icon_size = 20
            icon_svg = icon_svg_inline(icon_name, self.p.accent, x, y + top_pad + 2, icon_size)
            txt_x = x + icon_size + 8
            svg_t, end_y = svg_text_block(raw_text, txt_x, y + top_pad + fs * 0.85,
                                          width - icon_size - 8, fs, color, self.sans, weight,
                                          lh_factor=1.3)
            # Separator line
            sep_y = end_y + 8
            svgs.append(svg_line(x, sep_y, x + width * 0.4, sep_y, self.p.accent, 1.5, 0.4))
            svgs.append(icon_svg)
            svgs.append(svg_t)
            total_h = top_pad + (sep_y - (y + top_pad)) + 14 + bot_pad
            return '\n'.join(svgs), total_h

        else:  # H3+
            fs = 17
            color = self.p.fg
            weight = '600'
            top_pad = 16
            bot_pad = 6
            # Bullet accent
            svgs.append(f'<rect x="{x}" y="{y + top_pad + 4}" width="3" height="{fs * 0.7:.0f}" '
                        f'fill="{self.p.accent2}" rx="1" opacity="0.8"/>')
            svg_t, end_y = svg_text_block(raw_text, x + 10, y + top_pad + fs,
                                          width - 10, fs, color, self.sans, weight)
            svgs.append(svg_t)
            total_h = top_pad + (end_y - (y + top_pad)) + bot_pad + fs * 0.3
            return '\n'.join(svgs), total_h

    # ── Paragraph ─────────────────────────────────────────────────────────────

    def _paragraph(self, block, x, y, width) -> tuple[str, float]:
        text = block['text']
        if not text.strip():
            return '', 8
        fs = self.fs
        top_pad = 6
        svg_t, end_y = svg_text_block(text, x, y + top_pad + fs, width, fs,
                                      self.p.fg, self.sans, 'normal', lh_factor=1.65)
        lines = wrap_text(text, width, fs)
        h = len(lines) * line_height(fs, 1.65) + top_pad + 8
        return svg_t, h

    # ── Code block ────────────────────────────────────────────────────────────

    def _code(self, block, x, y, width) -> tuple[str, float]:
        top_pad = 10
        svg_c, h = render_code_svg(
            block['text'], block.get('lang', ''),
            x, y + top_pad, width, font_size=13,
            theme_style=self.code_style,
            bg_color=self.p.code_bg,
            border_color=self.p.border.replace('40', '80'),
        )
        return svg_c, h + top_pad + 10

    # ── Blockquote ────────────────────────────────────────────────────────────

    def _blockquote(self, block, x, y, width) -> tuple[str, float]:
        text = block['text']
        fs = self.fs
        top_pad = 10
        inner_pad = 16
        inner_w = width - inner_pad * 2 - 6
        lines = wrap_text(text, inner_w, fs)
        lh = line_height(fs, 1.55)
        content_h = len(lines) * lh
        box_h = content_h + inner_pad * 2

        bg = self.p.bg2
        border = self.p.accent
        svgs = [
            f'<rect x="{x}" y="{y + top_pad}" width="{width}" height="{box_h}" '
            f'fill="{bg}" rx="6" opacity="0.8"/>',
            f'<rect x="{x}" y="{y + top_pad}" width="4" height="{box_h}" '
            f'fill="{border}" rx="2"/>',
        ]
        # Quote icon
        svgs.append(
            f'<text x="{x + 12}" y="{y + top_pad + inner_pad + 8}" '
            f'font-size="28" fill="{border}" opacity="0.3" '
            f'font-family="Georgia, serif">“</text>'
        )
        svg_t, _ = svg_text_block(text, x + inner_pad + 6, y + top_pad + inner_pad + fs,
                                  inner_w, fs, self.p.fg2, self.sans, 'normal',
                                  lh_factor=1.55, opacity=0.9)
        svgs.append(svg_t)
        return '\n'.join(svgs), box_h + top_pad + 10

    # ── List ──────────────────────────────────────────────────────────────────

    def _list(self, block, x, y, width) -> tuple[str, float]:
        items = block.get('items', [])
        ordered = block.get('ordered', False)
        fs = self.fs
        top_pad = 6
        lh = line_height(fs, 1.55)
        svgs = []
        cur_y = y + top_pad

        for i, item in enumerate(items):
            if not item.strip():
                continue
            indent = 24
            inner_w = width - indent
            lines = wrap_text(item, inner_w, fs)
            item_h = len(lines) * lh

            # Bullet / number
            if ordered:
                bullet = f'{i + 1}.'
                svgs.append(svg_text(bullet, x + 4, cur_y + fs, fs, self.p.accent,
                                     self.sans, '700'))
            else:
                # Colored diamond bullet
                bx = x + 6
                by = cur_y + fs * 0.55
                svgs.append(f'<rect x="{bx - 4}" y="{by - 4}" width="7" height="7" '
                             f'fill="{self.p.accent}" rx="1" '
                             f'transform="rotate(45,{bx},{by})"/>')

            svg_t, _ = svg_text_block(item, x + indent, cur_y + fs, inner_w, fs,
                                      self.p.fg, self.sans, lh_factor=1.55)
            svgs.append(svg_t)
            cur_y += item_h + 4

        return '\n'.join(svgs), (cur_y - y) + top_pad

    # ── Table ─────────────────────────────────────────────────────────────────

    def _table(self, block, x, y, width) -> tuple[str, float]:
        head = block.get('head', [])
        rows = block.get('rows', [])
        if not head and not rows:
            return '', 0

        fs = 13
        row_h = 32
        col_n = max(len(head), max((len(r) for r in rows), default=0))
        if col_n == 0:
            return '', 0
        col_w = width / col_n
        top_pad = 8
        total_rows = 1 + len(rows)
        table_h = total_rows * row_h + top_pad

        # ClipPath to contain all cell text within the table
        import hashlib
        tbl_id = f'tbl_{abs(hash((x, y, width)))}'
        clip_rect = (f'<clipPath id="{tbl_id}">'
                     f'<rect x="{x}" y="{y + top_pad}" width="{width}" '
                     f'height="{total_rows * row_h}"/></clipPath>')

        svgs = [clip_rect]
        # Outer rect
        svgs.append(f'<rect x="{x}" y="{y + top_pad}" width="{width}" '
                    f'height="{total_rows * row_h}" fill="{self.p.bg2}" rx="6" opacity="0.6"/>')

        cell_w = col_w - 12  # inner cell width for truncation
        max_chars = max(4, int(cell_w / (fs * 0.55)))

        # Header
        svgs.append(f'<rect x="{x}" y="{y + top_pad}" width="{width}" height="{row_h}" '
                    f'fill="{self.p.accent}" rx="6" opacity="0.25"/>')
        svgs.append(f'<g clip-path="url(#{tbl_id})">')
        for ci, cell in enumerate(head):
            cx = x + ci * col_w + 8
            label = _escape(str(cell)[:max_chars])
            svgs.append(svg_text(label, cx, y + top_pad + row_h * 0.65,
                                 fs, self.p.accent, self.sans, '700'))

        # Rows
        for ri, row in enumerate(rows):
            ry = y + top_pad + (ri + 1) * row_h
            if ri % 2 == 1:
                svgs.append(f'<rect x="{x}" y="{ry}" width="{width}" height="{row_h}" '
                             f'fill="{self.p.table_alt}" rx="0" opacity="0.5"/>')
            for ci, cell in enumerate(row):
                cx = x + ci * col_w + 8
                label = _escape(str(cell)[:max_chars])
                svgs.append(svg_text(label, cx, ry + row_h * 0.65,
                                     fs, self.p.fg, self.sans))
        svgs.append('</g>')
        # Column dividers
        for ci in range(1, col_n):
            lx = x + ci * col_w
            svgs.append(svg_line(lx, y + top_pad, lx, y + top_pad + total_rows * row_h,
                                 self.p.border, 1, 0.5))
        # Row dividers
        for ri in range(1, total_rows):
            ry = y + top_pad + ri * row_h
            svgs.append(svg_line(x, ry, x + width, ry, self.p.border, 0.5, 0.4))

        return '\n'.join(svgs), table_h + 10

    # ── HR ────────────────────────────────────────────────────────────────────

    def _hr(self, x, y, width) -> tuple[str, float]:
        mid = y + 12
        svgs = [
            svg_line(x, mid, x + width * 0.35, mid, self.p.accent, 1, 0.3),
            f'<circle cx="{x + width * 0.5}" cy="{mid}" r="3" fill="{self.p.accent}" opacity="0.4"/>',
            svg_line(x + width * 0.65, mid, x + width, mid, self.p.accent, 1, 0.3),
        ]
        return '\n'.join(svgs), 24
