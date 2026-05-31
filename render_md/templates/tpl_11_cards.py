"""TPL-11 — Cartes flottantes (cards grid).
Idéal pour : IA, machine learning, concepts multiples."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 95
CARD_GAP = 10
CARD_PAD = 14


class Template11Cards(BaseTemplate):
    """Floating cards grid — one card per section, masonry-like."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        sans = 'Inter, system-ui, -apple-system, sans-serif'

        # ── Background ────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('bg_g', '0', '0', '1', '1', [
            ('0%', p.bg, 1.0), ('100%', p.bg2, 1.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{H}" fill="url(#bg_g)"/>')
        svgs.append(self._dot_grid(0, 0, W, H, p.accent, spacing=22, opacity=0.07))

        # ── Header ────────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('hdr', '0', '0', '1', '1', [
            ('0%', p.accent, 1.0), ('100%', p.accent2, 0.8),
        ]))
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="url(#hdr)"/>')
        # Diagonal cut
        svgs.append(f'<polygon points="{W},{HEADER_H} {W},{HEADER_H * 0.5} '
                    f'{W * 0.7},{HEADER_H}" fill="{p.bg}" opacity="0.1"/>')

        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', W - PAD - 44, HEADER_H // 2 - 22, 44))

        title = self.doc.get('title', 'Sans titre')
        svgs.append(f'<text x="{PAD}" y="{HEADER_H // 2}" font-size="28" fill="white" '
                    f'font-family="{sans}" font-weight="900" letter-spacing="-0.5">'
                    f'{_escape(title[:55])}</text>')

        meta = ' · '.join(x for x in [
            self.doc.get('author',''), self.doc.get('date',''),
            self.doc.get('level','').capitalize()
        ] if x)
        if meta:
            svgs.append(f'<text x="{PAD}" y="{HEADER_H // 2 + 20}" font-size="11" '
                        f'fill="white" font-family="{sans}" opacity="0.75">{_escape(meta)}</text>')

        # Tags inline
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = PAD
        for tag in tags[:6]:
            tw = len(tag) * 6 + 14
            svgs.append(f'<rect x="{tag_x}" y="{HEADER_H - 24}" width="{tw}" height="16" '
                        f'fill="white" rx="8" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 7}" y="{HEADER_H - 12}" font-size="9" '
                        f'fill="white" font-family="{sans}">#{_escape(tag)}</text>')
            tag_x += tw + 6

        # ── Cards ─────────────────────────────────────────────────────────────
        # Split blocks into sections
        sections = []
        cur = None
        for block in self.blocks:
            if block['type'] == 'heading' and block['level'] in (1, 2, 3):
                if block['level'] == 1:
                    continue
                if cur:
                    sections.append(cur)
                cur = {'title': block['text'], 'level': block['level'], 'blocks': []}
            elif cur:
                cur['blocks'].append(block)
        if cur:
            sections.append(cur)

        COLS = 3
        avail_w = W - PAD * 2
        col_w = (avail_w - CARD_GAP * (COLS - 1)) // COLS
        col_tops = [HEADER_H + 12] * COLS
        renderer = BlockRenderer(p, self.doc['theme'], body_font_size=12)

        # Accent colors cycling
        accent_cycle = [p.accent, p.accent2, p.heading,
                        p.accent2, p.accent, p.heading]

        for sec_i, sec in enumerate(sections):
            # Estimate height
            title_h = 36
            content_h = 0
            for block in sec['blocks'][:4]:
                _, bh = renderer.render_block(block, 0, 0, col_w - CARD_PAD * 2)
                content_h += bh
            card_h = title_h + content_h + CARD_PAD * 2
            card_h = max(card_h, 80)

            # Shortest column
            col_idx = col_tops.index(min(col_tops))
            cx = PAD + col_idx * (col_w + CARD_GAP)
            cy = col_tops[col_idx]

            if cy + card_h > H - 16:
                continue

            # Card shadow (offset rect)
            svgs.append(f'<rect x="{cx + 4}" y="{cy + 4}" width="{col_w}" height="{card_h}" '
                        f'fill="{p.accent}" rx="10" opacity="0.06"/>')
            # Card body
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{col_w}" height="{card_h}" '
                        f'fill="{p.bg2}" rx="10" stroke="{p.border}" stroke-width="1"/>')

            # Accent top bar per card
            bar_color = accent_cycle[sec_i % len(accent_cycle)]
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{col_w}" height="4" '
                        f'fill="{bar_color}" rx="2" opacity="0.85"/>')

            # Card number badge
            svgs.append(f'<rect x="{cx + col_w - 28}" y="{cy + 8}" width="20" height="20" '
                        f'fill="{bar_color}" rx="4" opacity="0.15"/>')
            svgs.append(f'<text x="{cx + col_w - 18}" y="{cy + 21}" font-size="10" '
                        f'fill="{bar_color}" font-family="{sans}" font-weight="700" '
                        f'text-anchor="middle">{sec_i + 1:02d}</text>')

            # Card title
            svgs.append(f'<text x="{cx + CARD_PAD}" y="{cy + CARD_PAD + 18}" '
                        f'font-size="13" fill="{bar_color}" '
                        f'font-family="{sans}" font-weight="800">'
                        f'{_escape(sec["title"][:38])}</text>')
            # Separator
            svgs.append(f'<line x1="{cx + CARD_PAD}" y1="{cy + CARD_PAD + 24}" '
                        f'x2="{cx + col_w - CARD_PAD}" y2="{cy + CARD_PAD + 24}" '
                        f'stroke="{p.border}" stroke-width="1"/>')

            # Content
            inner_y = cy + title_h + CARD_PAD
            for block in sec['blocks'][:4]:
                if inner_y >= cy + card_h - CARD_PAD:
                    break
                svg_b, bh = renderer.render_block(
                    block, cx + CARD_PAD, inner_y, col_w - CARD_PAD * 2
                )
                if svg_b:
                    svgs.append(svg_b)
                inner_y += bh

            col_tops[col_idx] += card_h + CARD_GAP

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<text x="{W // 2}" y="{H - 5}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="middle" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
