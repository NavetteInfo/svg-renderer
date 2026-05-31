"""TPL-02 — Fiche technique 2 colonnes (light).
Idéal pour : Réseau, protocoles, documentation."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


META_W = 230
HEADER_H = 72


def _split_blocks(blocks):
    """Split block list roughly in half at a heading boundary."""
    h2_indices = [i for i, b in enumerate(blocks)
                  if b['type'] == 'heading' and b['level'] <= 3]
    if len(h2_indices) >= 2:
        mid = h2_indices[len(h2_indices) // 2]
        return blocks[:mid], blocks[mid:]
    mid = max(1, len(blocks) // 2)
    return blocks[:mid], blocks[mid:]


class Template02TwoColLight(BaseTemplate):
    """Academic-style two-column layout on a light background."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        sans = 'Inter, system-ui, -apple-system, sans-serif'

        # ── Background ────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('bg_g', '0', '0', '0', '1', [
            ('0%', p.bg, 1.0), ('100%', p.bg2, 1.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{H}" fill="url(#bg_g)"/>')

        # Subtle dot grid
        svgs.append(self._dot_grid(0, 0, W, H, p.accent, spacing=28, opacity=0.06))

        # ── Top header bar ────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('hdr_g', '0', '0', '1', '0', [
            ('0%', p.accent, 1.0), ('70%', p.accent2, 0.8), ('100%', p.bg, 0.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="url(#hdr_g)"/>')

        # Title in header
        title = self.doc.get('title', 'Sans titre')
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', PAD - 8, HEADER_H // 2 - 18, 36))
        svg_t, _ = svg_text_block(title, PAD + 34, HEADER_H // 2 + 8,
                                  W - PAD * 2 - 34, 22, 'white', sans, '800',
                                  lh_factor=1.1, letter_spacing=-0.3)
        svgs.append(svg_t)

        # Meta chips (level, date, author)
        chip_x = W - PAD
        for val, size in [
            (self.doc.get('date', ''), 10),
            (self.doc.get('author', ''), 10),
            (self.doc.get('level', '').capitalize(), 10),
        ]:
            if val:
                tw = len(val) * 6 + 16
                chip_x -= tw + 6
                svgs.append(f'<rect x="{chip_x}" y="{HEADER_H // 2 - 10}" '
                             f'width="{tw}" height="18" fill="white" rx="9" opacity="0.2"/>')
                svgs.append(f'<text x="{chip_x + 8}" y="{HEADER_H // 2 + 4}" '
                             f'font-size="{size}" fill="white" font-family="{sans}" '
                             f'opacity="0.9">{_escape(val)}</text>')

        # ── Left meta column ──────────────────────────────────────────────────
        svgs.append(f'<rect x="0" y="{HEADER_H}" width="{META_W}" height="{H - HEADER_H}" '
                    f'fill="{p.accent}" rx="0" opacity="0.07"/>')
        svgs.append(f'<line x1="{META_W}" y1="{HEADER_H}" x2="{META_W}" y2="{H}" '
                    f'stroke="{p.accent}" stroke-width="1" opacity="0.2"/>')

        meta_y = HEADER_H + 28
        # Tags
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        svgs.append(f'<text x="16" y="{meta_y}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" font-weight="700" letter-spacing="2" '
                    f'opacity="0.6">MOTS-CLÉS</text>')
        meta_y += 14
        for tag in tags[:8]:
            tw = min(len(tag) * 7 + 16, META_W - 28)
            svgs.append(f'<rect x="16" y="{meta_y - 12}" width="{tw}" height="20" '
                        f'fill="{p.accent}" rx="4" opacity="0.12"/>')
            svgs.append(f'<text x="24" y="{meta_y}" font-size="11" fill="{p.accent}" '
                        f'font-family="{sans}" font-weight="600">#{_escape(tag)}</text>')
            meta_y += 24
            if meta_y > H * 0.4:
                break

        # Section TOC
        meta_y += 12
        svgs.append(f'<line x1="16" y1="{meta_y}" x2="{META_W - 16}" y2="{meta_y}" '
                    f'stroke="{p.border}" stroke-width="1"/>')
        meta_y += 16
        svgs.append(f'<text x="16" y="{meta_y}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" font-weight="700" letter-spacing="2" '
                    f'opacity="0.6">SECTIONS</text>')
        meta_y += 16
        for block in self.blocks:
            if block['type'] == 'heading' and block['level'] == 2:
                label = block['text'][:28] + ('…' if len(block['text']) > 28 else '')
                svgs.append(f'<text x="16" y="{meta_y}" font-size="11" fill="{p.accent}" '
                             f'font-family="{sans}" font-weight="600">→ {_escape(label)}</text>')
                meta_y += 18
            elif block['type'] == 'heading' and block['level'] == 3:
                label = block['text'][:26] + ('…' if len(block['text']) > 26 else '')
                svgs.append(f'<text x="26" y="{meta_y}" font-size="10" fill="{p.fg2}" '
                             f'font-family="{sans}">· {_escape(label)}</text>')
                meta_y += 16
            if meta_y > H - 60:
                break

        # Footer brand in left col
        svgs.append(f'<text x="{META_W // 2}" y="{H - 10}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="middle" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        # ── Two content columns ───────────────────────────────────────────────
        content_x = META_W
        content_w = W - META_W
        col_w = content_w // 2 - PAD * 1.5
        col1_x = content_x + PAD
        col2_x = content_x + content_w // 2 + PAD // 2

        # Column divider
        div_x = content_x + content_w // 2
        svgs.append(f'<line x1="{div_x}" y1="{HEADER_H + 16}" x2="{div_x}" y2="{H - 20}" '
                    f'stroke="{p.border}" stroke-width="1" opacity="0.4"/>')

        renderer = BlockRenderer(p, self.doc['theme'])
        left_blocks, right_blocks = _split_blocks(
            [b for b in self.blocks if not (b['type'] == 'heading' and b.get('level') == 1)]
        )

        body_top = HEADER_H + 16
        for col_x, col_blocks in [(col1_x, left_blocks), (col2_x, right_blocks)]:
            cur_y = body_top
            for block in col_blocks:
                if cur_y >= H - 24:
                    break
                svg_b, h = renderer.render_block(block, col_x, cur_y, col_w)
                if svg_b:
                    svgs.append(svg_b)
                cur_y += h

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<rect x="{content_x}" y="{H - 18}" width="{content_w}" height="18" '
                    f'fill="{p.accent}" opacity="0.07"/>')
        svgs.append(f'<text x="{W - PAD}" y="{H - 5}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.5">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
