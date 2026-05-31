"""TPL-05 — Cheatsheet dense (carte de référence).
Idéal pour : aide-mémoire, cheatsheets, référence rapide."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient, rect
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 56
COLS = 3
CARD_PAD = 12
CARD_GAP = 8


def _section_blocks(blocks):
    """Group blocks into sections by H2/H3 headings."""
    sections = []
    current = None
    for block in blocks:
        if block['type'] == 'heading' and block['level'] in (1, 2, 3):
            if current is not None:
                sections.append(current)
            current = {'title': block['text'], 'level': block['level'], 'blocks': []}
        elif current is not None:
            current['blocks'].append(block)
        elif block['type'] not in ('heading',):
            # Content before any heading
            if not sections:
                current = {'title': '', 'level': 2, 'blocks': [block]}
    if current is not None:
        sections.append(current)
    return [s for s in sections if s['title'] or s['blocks']]


class Template05Cheatsheet(BaseTemplate):
    """Dense card grid layout — maximizes information density."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        sans = 'Inter, system-ui, -apple-system, sans-serif'

        # ── Background ────────────────────────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{H}" fill="{p.bg}"/>')
        svgs.append(self._dot_grid(0, 0, W, H, p.accent, spacing=20, opacity=0.07))

        # ── Compact header ────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('hdr', '0', '0', '1', '0', [
            ('0%', p.accent, 1.0), ('100%', p.accent2, 0.6),
        ]))
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="url(#hdr)"/>')

        # Icon + title
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', PAD - 6, HEADER_H // 2 - 14, 28))
        title = self.doc.get('title', 'Cheatsheet')
        svgs.append(f'<text x="{PAD + 30}" y="{HEADER_H // 2 + 6}" font-size="20" '
                    f'fill="white" font-family="{sans}" font-weight="800" '
                    f'letter-spacing="-0.5">{_escape(title[:60])}</text>')

        # Right: author + date
        date = self.doc.get('date', '')
        author = self.doc.get('author', '')
        info = ' · '.join(x for x in [author, date] if x)
        if info:
            svgs.append(f'<text x="{W - PAD}" y="{HEADER_H // 2 + 6}" font-size="10" '
                        f'fill="white" font-family="{sans}" text-anchor="end" opacity="0.7">'
                        f'{_escape(info)}</text>')

        # ── Card grid ─────────────────────────────────────────────────────────
        sections = _section_blocks(
            [b for b in self.blocks if not (b['type'] == 'heading' and b.get('level') == 1)]
        )

        avail_w = W - PAD * 2
        col_w = (avail_w - CARD_GAP * (COLS - 1)) // COLS
        card_x_starts = [PAD + i * (col_w + CARD_GAP) for i in range(COLS)]
        col_heights = [HEADER_H + 10] * COLS

        renderer = BlockRenderer(p, self.doc['theme'], body_font_size=12)

        for sec in sections:
            # Estimate card height
            title_h = 28 if sec['title'] else 0
            content_h = 0
            for block in sec['blocks']:
                _, bh = renderer.render_block(block, 0, 0, col_w - CARD_PAD * 2)
                content_h += bh
            card_h = title_h + content_h + CARD_PAD * 2

            # Choose shortest column
            col_idx = col_heights.index(min(col_heights))
            cx = card_x_starts[col_idx]
            cy = col_heights[col_idx]

            if cy + card_h > H - 10:
                continue  # Skip overflowing cards

            # Card background
            is_accent = sec['level'] <= 2
            cpid = f'cs_card_{len(col_heights)}_{col_idx}'
            defs_parts.append(
                f'<clipPath id="{cpid}">'
                f'<rect x="{cx}" y="{cy + 3}" width="{col_w}" height="{card_h - 3}"/>'
                f'</clipPath>'
            )
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{card_h}" '
                        f'fill="{p.bg2}" rx="8" stroke="{p.border}" stroke-width="1"/>')
            if is_accent:
                svgs.append(f'<rect x="{cx}" y="{cy}" width="{col_w}" height="3" '
                             f'fill="{p.accent}" rx="2" opacity="0.9"/>')

            # Card title
            if sec['title']:
                svgs.append(f'<text x="{cx + CARD_PAD}" y="{cy + CARD_PAD + 14}" '
                             f'font-size="13" fill="{p.accent}" '
                             f'font-family="{sans}" font-weight="700">'
                             f'{_escape(sec["title"][:36])}</text>')

            # Card content blocks — clipped to card boundary
            inner_svgs = []
            inner_y = cy + title_h + CARD_PAD
            for block in sec['blocks']:
                if inner_y >= cy + card_h - CARD_PAD:
                    break
                svg_b, bh = renderer.render_block(
                    block, cx + CARD_PAD, inner_y, col_w - CARD_PAD * 2
                )
                if svg_b:
                    inner_svgs.append(svg_b)
                inner_y += bh
            if inner_svgs:
                svgs.append(f'<g clip-path="url(#{cpid})">')
                svgs.extend(inner_svgs)
                svgs.append('</g>')

            col_heights[col_idx] += card_h + CARD_GAP

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<text x="{W // 2}" y="{H - 4}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="middle" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
