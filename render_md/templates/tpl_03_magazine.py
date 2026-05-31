"""TPL-03 — Magazine gradient.
Idéal pour : IA, tech moderne, sujets dynamiques."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HERO_H = 180
SIDEBAR_W = 200


class Template03Magazine(BaseTemplate):
    """Bold hero + 2 columns + accent sidebar — magazine layout."""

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
        svgs.append(self._dot_grid(0, 0, W, H, p.accent, spacing=30, opacity=0.05))

        # ── Hero ──────────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('hero_g', '0', '0', '1', '0', [
            ('0%', p.accent, 1.0), ('60%', p.accent2, 0.7), ('100%', p.bg, 0.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{HERO_H}" fill="url(#hero_g)"/>')

        # Geometric accent — diagonal slice
        svgs.append(f'<polygon points="0,{HERO_H} {W * 0.55},{HERO_H} {W * 0.4},0 0,0" '
                    f'fill="{p.accent2}" opacity="0.1"/>')
        # Large decorative circle
        svgs.append(f'<circle cx="{W - 100}" cy="{HERO_H // 2}" r="{HERO_H * 0.65}" '
                    f'fill="{p.accent}" opacity="0.06"/>')
        svgs.append(f'<circle cx="{W - 80}" cy="{HERO_H // 2}" r="{HERO_H * 0.35}" '
                    f'fill="{p.accent}" opacity="0.07"/>')

        # Icon
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', W - PAD - 52, HERO_H // 2 - 26, 52))

        # Level pill
        level = self.doc.get('level', '')
        if level:
            lc = {'debutant': '#A8FF78', 'intermediaire': '#FFD700', 'avance': '#FF6B6B'}.get(level, 'white')
            svgs.append(f'<rect x="{PAD}" y="18" width="{len(level) * 7 + 20}" height="22" '
                        f'fill="{lc}" rx="11" opacity="0.2"/>')
            svgs.append(f'<text x="{PAD + 10}" y="33" font-size="11" fill="{lc}" '
                        f'font-family="{sans}" font-weight="700">{_escape(level.upper())}</text>')

        # Title — big
        title = self.doc.get('title', 'Sans titre')
        title_lines = wrap_text(title, W - PAD * 2 - 100, 36)
        lh = line_height(36, 1.1)
        svgs.append(f'<text x="{PAD}" y="62" font-size="36" fill="white" '
                    f'font-family="{sans}" font-weight="900" letter-spacing="-1">')
        for i, tl in enumerate(title_lines[:3]):
            dy = '0' if i == 0 else f'{lh:.0f}'
            svgs.append(f'  <tspan x="{PAD}" dy="{dy}">{_escape(tl)}</tspan>')
        svgs.append('</text>')

        # Author / date below title
        info_y = 62 + len(title_lines[:3]) * lh + 8
        author = self.doc.get('author', '')
        date = self.doc.get('date', '')
        if author or date:
            meta = ' · '.join(x for x in [author, date] if x)
            svgs.append(f'<text x="{PAD}" y="{info_y:.0f}" font-size="12" fill="white" '
                        f'font-family="{sans}" opacity="0.7">{_escape(meta)}</text>')

        # Tags bar
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = PAD
        tag_y = info_y + 20
        for tag in tags[:7]:
            tw = len(tag) * 6 + 14
            svgs.append(f'<rect x="{tag_x}" y="{tag_y - 12}" width="{tw}" height="18" '
                        f'fill="white" rx="9" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 7}" y="{tag_y}" font-size="10" fill="white" '
                        f'font-family="{sans}">#{_escape(tag)}</text>')
            tag_x += tw + 6

        # ── Right sidebar ─────────────────────────────────────────────────────
        sb_x = W - SIDEBAR_W
        svgs.append(f'<rect x="{sb_x}" y="{HERO_H}" width="{SIDEBAR_W}" height="{H - HERO_H}" '
                    f'fill="{p.accent}" rx="0" opacity="0.07"/>')
        svgs.append(f'<line x1="{sb_x}" y1="{HERO_H}" x2="{sb_x}" y2="{H}" '
                    f'stroke="{p.accent}" stroke-width="1" opacity="0.2"/>')

        sb_y = HERO_H + 22
        svgs.append(f'<text x="{sb_x + 14}" y="{sb_y}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" font-weight="700" letter-spacing="2" opacity="0.6">'
                    f'DANS CE TUTORIEL</text>')
        sb_y += 18
        h2s = [b for b in self.blocks if b['type'] == 'heading' and b['level'] == 2]
        for i, h in enumerate(h2s[:10]):
            num_x = sb_x + 14
            svgs.append(f'<text x="{num_x}" y="{sb_y}" font-size="20" fill="{p.accent}" '
                        f'font-family="{sans}" font-weight="900" opacity="0.15">{i+1:02d}</text>')
            label = h['text'][:24] + ('…' if len(h['text']) > 24 else '')
            svgs.append(f'<text x="{num_x + 28}" y="{sb_y - 4}" font-size="11" '
                        f'fill="{p.fg}" font-family="{sans}" font-weight="600">'
                        f'{_escape(label)}</text>')
            sb_y += 28
            if sb_y > H - 60:
                break

        # NavetteInfo brand on sidebar
        svgs.append(f'<text x="{sb_x + SIDEBAR_W // 2}" y="{H - 10}" font-size="9" '
                    f'fill="{p.fg2}" font-family="{sans}" text-anchor="middle" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        # ── Main body (2 cols between hero and sidebar) ───────────────────────
        body_x = PAD
        body_y = HERO_H + 16
        body_w = W - SIDEBAR_W - PAD * 2
        col_w = body_w // 2 - 12

        # Find split point at H2 boundary
        body_blocks = [b for b in self.blocks
                       if not (b['type'] == 'heading' and b.get('level') == 1)]
        h2_idx = [i for i, b in enumerate(body_blocks) if b['type'] == 'heading' and b['level'] == 2]
        if len(h2_idx) >= 2:
            split = h2_idx[len(h2_idx) // 2]
            col1, col2 = body_blocks[:split], body_blocks[split:]
        else:
            mid = max(1, len(body_blocks) // 2)
            col1, col2 = body_blocks[:mid], body_blocks[mid:]

        # Column divider
        div_x = body_x + col_w + 12
        svgs.append(f'<line x1="{div_x}" y1="{body_y}" x2="{div_x}" y2="{H - 20}" '
                    f'stroke="{p.border}" stroke-width="1" opacity="0.3"/>')

        renderer = BlockRenderer(p, self.doc['theme'])
        for cx, blocks in [(body_x, col1), (body_x + col_w + 24, col2)]:
            cy = body_y
            for block in blocks:
                if cy >= H - 24:
                    break
                svg_b, bh = renderer.render_block(block, cx, cy, col_w)
                if svg_b:
                    svgs.append(svg_b)
                cy += bh

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<rect y="{H - 16}" width="{W}" height="16" '
                    f'fill="{p.accent}" opacity="0.12"/>')
        svgs.append(f'<text x="{W - PAD}" y="{H - 4}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.5">navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
