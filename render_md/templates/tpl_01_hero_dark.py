"""TPL-01 — Hero Dark: grande bannière + corps monokolonne.
Idéal pour : Cyber, IA, thèmes dramatiques."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import rect, svg_root, linear_gradient, clip_path
from ..layout import wrap_text, line_height, svg_text_block, _escape
from ..theme import icon_svg_inline, THEME_ICONS


HERO_H = 220
TAG_H = 28


class Template01HeroDark(BaseTemplate):
    """Hero full-width + single column body on dark background."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts = []
        svgs = []

        # ── Background ────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('bg_grad', '0', '0', '0', '1', [
            ('0%', p.bg, 1.0),
            ('100%', p.bg2, 1.0),
        ]))
        defs_parts.append(linear_gradient('hero_grad', '0', '0', '1', '1', [
            ('0%', p.accent, 0.9),
            ('50%', p.bg2, 0.95),
            ('100%', p.bg, 1.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{H}" fill="url(#bg_grad)"/>')

        # ── Scan lines texture ─────────────────────────────────────────────────
        svgs.append(self._scan_lines(0, 0, W, H, p.fg, spacing=3, opacity=0.018))

        # ── Hero band ─────────────────────────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{HERO_H}" fill="url(#hero_grad)" opacity="0.92"/>')

        # Corner decorations
        svgs.append(self._corner_decoration(PAD - 10, 16, 40, p.accent, 0.6))
        svgs.append(self._corner_decoration(W - PAD - 30, 16, 40, p.accent, 0.6))

        # Geometric accent shapes
        svgs.append(f'<polygon points="{W * 0.72},{HERO_H} {W},{HERO_H * 0.4} {W},{HERO_H}" '
                    f'fill="{p.bg}" opacity="0.5"/>')
        svgs.append(f'<circle cx="{W - 80}" cy="50" r="120" fill="{p.accent}" opacity="0.04"/>')

        # Theme icon (large, decorative)
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, p.accent, W - PAD - 64, HERO_H // 2 - 32, 64))

        # Level badge
        level = self.doc.get('level', '')
        if level:
            level_colors = {'debutant': '#50FA7B', 'intermediaire': '#FFB86C', 'avance': '#FF5555'}
            lc = level_colors.get(level, p.accent)
            svgs.append(f'<rect x="{PAD}" y="20" width="100" height="22" '
                        f'fill="{lc}" rx="3" opacity="0.2"/>')
            svgs.append(f'<text x="{PAD + 8}" y="35" font-size="11" fill="{lc}" '
                        f'font-family="Inter, system-ui, sans-serif" font-weight="700" '
                        f'letter-spacing="1.5">{_escape(level.upper())}</text>')

        # Title
        title = self.doc.get('title', 'Sans titre')
        title_lines = wrap_text(title, W - PAD * 2 - 100, 38)
        lh = line_height(38, 1.1)
        svgs.append(
            f'<text x="{PAD}" y="72" font-size="38" fill="{p.heading}" '
            f'font-family="Inter, system-ui, sans-serif" font-weight="900" '
            f'letter-spacing="-1">'
        )
        for i, tl in enumerate(title_lines[:3]):
            dy = '0' if i == 0 else f'{lh:.0f}'
            svgs.append(f'  <tspan x="{PAD}" dy="{dy}">{_escape(tl)}</tspan>')
        svgs.append('</text>')

        # Accent underline below title
        title_bottom = 72 + (len(title_lines[:3]) - 1) * lh + 10
        svgs.append(f'<rect x="{PAD}" y="{title_bottom:.0f}" width="80" height="3" '
                    f'fill="{p.accent}" rx="1.5"/>')

        # Author + date
        meta_y = title_bottom + 22
        author = self.doc.get('author', '')
        date = self.doc.get('date', '')
        meta_parts = [x for x in [author, date] if x]
        if meta_parts:
            svgs.append(
                f'<text x="{PAD}" y="{meta_y:.0f}" font-size="12" fill="{p.fg2}" '
                f'font-family="Inter, system-ui, sans-serif">'
                f'{_escape(" · ".join(meta_parts))}</text>'
            )

        # Tags
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = PAD
        tag_y = meta_y + 20
        for tag in tags[:6]:
            tw = len(tag) * 7 + 16
            svgs.append(f'<rect x="{tag_x}" y="{tag_y - 14}" width="{tw}" height="20" '
                        f'fill="{p.accent}" rx="3" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 8}" y="{tag_y}" font-size="10" fill="{p.accent}" '
                        f'font-family="Inter, system-ui, sans-serif" font-weight="600">'
                        f'#{_escape(tag)}</text>')
            tag_x += tw + 6

        # NavetteInfo brand
        svgs.append(f'<text x="{W - PAD}" y="{HERO_H - 14}" font-size="11" fill="{p.fg2}" '
                    f'font-family="Inter, system-ui, sans-serif" text-anchor="end" opacity="0.6">'
                    f'NavetteInfo</text>')

        # ── Body ──────────────────────────────────────────────────────────────
        body_x = PAD
        body_y = HERO_H + 28
        body_w = W - PAD * 2
        renderer = BlockRenderer(p, self.doc['theme'])

        cur_y = body_y
        for block in self.blocks:
            if block['type'] == 'heading' and block.get('level') == 1:
                continue  # Already rendered as hero title
            if cur_y >= H - 40:
                break
            available_h = H - cur_y - 20
            svg_b, h = renderer.render_block(block, body_x, cur_y, body_w)
            if h > available_h + 60:
                h = available_h
            if svg_b:
                svgs.append(svg_b)
            cur_y += h

        # ── Footer line ───────────────────────────────────────────────────────
        svgs.append(f'<line x1="{PAD}" y1="{H - 22}" x2="{W - PAD}" y2="{H - 22}" '
                    f'stroke="{p.border}" stroke-width="1"/>')
        svgs.append(f'<text x="{PAD}" y="{H - 8}" font-size="10" fill="{p.fg2}" '
                    f'font-family="Inter, system-ui, sans-serif" opacity="0.5">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
