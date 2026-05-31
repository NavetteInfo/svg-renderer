"""TPL-07 — Sidebar Light: panneau latéral + corps propre.
Idéal pour : Travail, Réseau, Santé (thèmes clairs)."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import rect, svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


SIDEBAR_W = 220
TOPBAR_H = 60


class Template07SidebarLight(BaseTemplate):
    """Clean light layout with colored left sidebar and structured body."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts = []
        svgs = []

        sans = 'Inter, system-ui, -apple-system, sans-serif'

        # ── Background ────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('main_bg', '0', '0', '1', '1', [
            ('0%', p.bg, 1.0),
            ('100%', p.bg2, 1.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{H}" fill="url(#main_bg)"/>')

        # ── Sidebar (left, colored) ───────────────────────────────────────────
        defs_parts.append(linear_gradient('sb_grad', '0', '0', '0', '1', [
            ('0%', p.accent, 1.0),
            ('100%', p.accent2, 1.0),
        ]))
        svgs.append(f'<rect width="{SIDEBAR_W}" height="{H}" fill="url(#sb_grad)"/>')

        # Dot grid on sidebar (white dots)
        svgs.append(self._dot_grid(0, 0, SIDEBAR_W, H, '#FFFFFF', spacing=22, opacity=0.1))

        # Large circle decoration
        svgs.append(f'<circle cx="{SIDEBAR_W * 0.5}" cy="{H * 0.72}" r="110" '
                    f'fill="white" opacity="0.05"/>')
        svgs.append(f'<circle cx="{SIDEBAR_W * 0.5}" cy="{H * 0.72}" r="70" '
                    f'fill="white" opacity="0.04"/>')

        # Theme icon (large, white)
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, '#FFFFFF', SIDEBAR_W // 2 - 28, 28, 56))

        # Title on sidebar
        title = self.doc.get('title', 'Sans titre')
        title_lines = wrap_text(title, SIDEBAR_W - 24, 18)
        title_y = 106
        svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{title_y}" font-size="18" '
                    f'fill="white" font-family="{sans}" font-weight="800" '
                    f'text-anchor="middle" letter-spacing="-0.3">')
        for i, tl in enumerate(title_lines[:4]):
            dy = '0' if i == 0 else '22'
            svgs.append(f'  <tspan x="{SIDEBAR_W // 2}" dy="{dy}">{_escape(tl)}</tspan>')
        svgs.append('</text>')

        # White underline
        uw_y = title_y + len(title_lines[:4]) * 22 + 10
        svgs.append(f'<rect x="{SIDEBAR_W // 2 - 25}" y="{uw_y}" width="50" height="2" '
                    f'fill="white" rx="1" opacity="0.5"/>')

        # Meta on sidebar
        meta_y = uw_y + 24
        author = self.doc.get('author', '')
        date = self.doc.get('date', '')
        level = self.doc.get('level', '')
        for meta_val, font_s, opacity in [
            (author, 12, 0.85),
            (date, 11, 0.65),
            (level.capitalize() if level else '', 11, 0.65),
        ]:
            if meta_val:
                svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{meta_y}" font-size="{font_s}" '
                             f'fill="white" font-family="{sans}" text-anchor="middle" '
                             f'opacity="{opacity}">{_escape(meta_val)}</text>')
                meta_y += font_s + 8

        # Tags on sidebar
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_y = meta_y + 10
        for tag in tags[:5]:
            tw = min(len(tag) * 7 + 20, SIDEBAR_W - 24)
            svgs.append(f'<rect x="{SIDEBAR_W // 2 - tw // 2}" y="{tag_y - 12}" '
                        f'width="{tw}" height="20" fill="white" rx="10" opacity="0.15"/>')
            svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{tag_y}" font-size="10" '
                        f'fill="white" font-family="{sans}" font-weight="600" '
                        f'text-anchor="middle">#{_escape(tag)}</text>')
            tag_y += 26
            if tag_y > H - 120:
                break

        # Section nav from headings
        nav_y = max(tag_y + 20, H * 0.55)
        headings = [b for b in self.blocks if b['type'] == 'heading' and b['level'] == 2][:6]
        if headings:
            svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{nav_y}" font-size="9" '
                        f'fill="white" font-family="{sans}" font-weight="700" '
                        f'text-anchor="middle" opacity="0.5" letter-spacing="2">SECTIONS</text>')
            nav_y += 16
            for h in headings:
                label = h['text'][:26] + ('…' if len(h['text']) > 26 else '')
                svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{nav_y}" font-size="11" '
                             f'fill="white" font-family="{sans}" text-anchor="middle" '
                             f'opacity="0.8">{_escape(label)}</text>')
                nav_y += 18
                if nav_y > H - 50:
                    break

        # NavetteInfo footer in sidebar
        svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{H - 12}" font-size="10" '
                    f'fill="white" font-family="{sans}" text-anchor="middle" opacity="0.45">'
                    f'navetteinfo.fr</text>')

        # ── Top bar (main area) ────────────────────────────────────────────────
        svgs.append(f'<rect x="{SIDEBAR_W}" y="0" width="{W - SIDEBAR_W}" height="{TOPBAR_H}" '
                    f'fill="{p.accent}" rx="0" opacity="0.08"/>')
        svgs.append(f'<line x1="{SIDEBAR_W}" y1="{TOPBAR_H}" x2="{W}" y2="{TOPBAR_H}" '
                    f'stroke="{p.accent}" stroke-width="1" opacity="0.2"/>')

        # Breadcrumb-style indicator
        theme_disp = self.doc.get('theme', 'général').capitalize()
        svgs.append(f'<text x="{SIDEBAR_W + PAD}" y="{TOPBAR_H // 2 - 4}" font-size="11" '
                    f'fill="{p.fg2}" font-family="{sans}" opacity="0.6">'
                    f'NavetteInfo / {_escape(theme_disp)}</text>')

        # Progress bar decoration
        bar_y = TOPBAR_H - 3
        svgs.append(f'<rect x="{SIDEBAR_W}" y="{bar_y}" width="{(W - SIDEBAR_W) * 0.65:.0f}" '
                    f'height="3" fill="{p.accent}" opacity="0.4"/>')

        # ── Body ──────────────────────────────────────────────────────────────
        body_x = SIDEBAR_W + PAD
        body_y = TOPBAR_H + 24
        body_w = W - SIDEBAR_W - PAD * 2

        renderer = BlockRenderer(p, self.doc['theme'], body_font_size=15)
        cur_y = body_y

        for block in self.blocks:
            if block['type'] == 'heading' and block.get('level') == 1:
                continue
            if cur_y >= H - 30:
                break
            svg_b, h = renderer.render_block(block, body_x, cur_y, body_w)
            if svg_b:
                svgs.append(svg_b)
            cur_y += h

        # ── Footer rule ───────────────────────────────────────────────────────
        svgs.append(f'<line x1="{SIDEBAR_W + PAD}" y1="{H - 22}" x2="{W - PAD}" y2="{H - 22}" '
                    f'stroke="{p.border}" stroke-width="1"/>')
        svgs.append(f'<text x="{W - PAD}" y="{H - 8}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.5">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
