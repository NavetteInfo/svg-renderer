"""TPL-08 — Rétro neon / Geek.
Idéal pour : Geek culture, gaming, Linux, open source."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 90


class Template08RetroNeon(BaseTemplate):
    """Pixel-aesthetic neon retro layout with grid background."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        mono = 'JetBrains Mono, Fira Code, Consolas, monospace'
        sans = 'Inter, system-ui, sans-serif'

        NEON1 = p.accent    # primary neon (green / magenta)
        NEON2 = p.accent2   # secondary neon

        # ── Background: dark + pixel grid ────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{H}" fill="{p.bg}"/>')

        # Pixel grid
        grid_size = 32
        xi = 0
        while xi <= W:
            svgs.append(f'<line x1="{xi}" y1="0" x2="{xi}" y2="{H}" '
                        f'stroke="{NEON1}" stroke-width="0.5" opacity="0.06"/>')
            xi += grid_size
        yi = 0
        while yi <= H:
            svgs.append(f'<line x1="0" y1="{yi}" x2="{W}" y2="{yi}" '
                        f'stroke="{NEON1}" stroke-width="0.5" opacity="0.06"/>')
            yi += grid_size

        # Scanlines
        svgs.append(self._scan_lines(0, 0, W, H, NEON1, spacing=3, opacity=0.04))

        # Glow effects (large blurred circles via opacity)
        svgs.append(f'<circle cx="{W * 0.15}" cy="{H * 0.2}" r="150" '
                    f'fill="{NEON1}" opacity="0.03"/>')
        svgs.append(f'<circle cx="{W * 0.85}" cy="{H * 0.8}" r="120" '
                    f'fill="{NEON2}" opacity="0.03"/>')

        # ── ASCII-style border ─────────────────────────────────────────────────
        border_w = 3
        for x, y, w, h in [
            (0, 0, W, border_w),          # top
            (0, H - border_w, W, border_w), # bottom
            (0, 0, border_w, H),           # left
            (W - border_w, 0, border_w, H), # right
        ]:
            svgs.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
                        f'fill="{NEON1}" opacity="0.6"/>')

        # Corner pixels (decorative)
        corner = 12
        for cx, cy in [(0, 0), (W - corner, 0), (0, H - corner), (W - corner, H - corner)]:
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{corner}" height="{corner}" '
                        f'fill="{NEON2}" opacity="0.4"/>')

        # ── Header ────────────────────────────────────────────────────────────
        svgs.append(f'<rect x="{border_w}" y="{border_w}" '
                    f'width="{W - border_w * 2}" height="{HEADER_H}" '
                    f'fill="{p.bg2}" opacity="0.8"/>')
        svgs.append(f'<line x1="{border_w}" y1="{HEADER_H + border_w}" '
                    f'x2="{W - border_w}" y2="{HEADER_H + border_w}" '
                    f'stroke="{NEON1}" stroke-width="2" opacity="0.7"/>')

        # Blinking cursor effect (static representation)
        svgs.append(f'<text x="{PAD}" y="32" font-size="13" fill="{NEON1}" '
                    f'font-family="{mono}" opacity="0.8">root@navetteinfo:~$</text>')
        svgs.append(f'<rect x="{PAD + 180}" y="18" width="9" height="16" '
                    f'fill="{NEON1}" opacity="0.9"/>')

        # Big title — neon glow simulation (layered text)
        title = self.doc.get('title', 'Sans titre')
        for ofs, op in [(2, 0.15), (1, 0.3), (0, 1.0)]:
            svgs.append(f'<text x="{PAD + ofs}" y="{60 + ofs}" font-size="28" '
                        f'fill="{NEON1}" font-family="{mono}" font-weight="700" '
                        f'opacity="{op}" letter-spacing="-0.5">'
                        f'{_escape(title[:58])}</text>')

        # Level + tags (right-aligned)
        level = self.doc.get('level', '')
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = W - PAD - border_w
        for tag in reversed(tags[:5]):
            tw = len(tag) * 8 + 14
            tag_x -= tw + 6
            svgs.append(f'<rect x="{tag_x}" y="14" width="{tw}" height="20" '
                        f'fill="{NEON2}" rx="2" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 7}" y="28" font-size="10" fill="{NEON2}" '
                        f'font-family="{mono}">{_escape(tag)}</text>')
        if level:
            svgs.append(f'<text x="{W - PAD - border_w}" y="60" font-size="10" '
                        f'fill="{NEON2}" font-family="{mono}" text-anchor="end" '
                        f'opacity="0.8">[{_escape(level)}]</text>')

        # ── Sidebar: ASCII TOC ────────────────────────────────────────────────
        SB_W = 220
        sb_x = W - SB_W - border_w
        svgs.append(f'<rect x="{sb_x}" y="{HEADER_H + border_w + 4}" '
                    f'width="{SB_W}" height="{H - HEADER_H - border_w * 2 - 4}" '
                    f'fill="{p.bg2}" opacity="0.4"/>')
        svgs.append(f'<line x1="{sb_x}" y1="{HEADER_H + border_w + 4}" '
                    f'x2="{sb_x}" y2="{H - border_w}" '
                    f'stroke="{NEON2}" stroke-width="1" opacity="0.4"/>')

        toc_y = HEADER_H + border_w + 20
        svgs.append(f'<text x="{sb_x + 10}" y="{toc_y}" font-size="10" fill="{NEON2}" '
                    f'font-family="{mono}" letter-spacing="2" opacity="0.7">// INDEX</text>')
        toc_y += 18
        for block in self.blocks:
            if block['type'] == 'heading' and block['level'] <= 3:
                indent = (block['level'] - 1) * 8
                color = NEON1 if block['level'] <= 2 else p.fg2
                label = block['text'][:24] + ('…' if len(block['text']) > 24 else '')
                prefix = '>>' if block['level'] == 1 else '>' if block['level'] == 2 else '--'
                svgs.append(f'<text x="{sb_x + 10 + indent}" y="{toc_y}" font-size="10" '
                             f'fill="{color}" font-family="{mono}" opacity="0.9">'
                             f'{_escape(prefix)} {_escape(label)}</text>')
                toc_y += 15
                if toc_y > H - 50:
                    break

        # Author / date bottom of sidebar
        svgs.append(f'<text x="{sb_x + 10}" y="{H - border_w - 20}" font-size="9" '
                    f'fill="{p.fg2}" font-family="{mono}" opacity="0.5">'
                    f'{_escape(self.doc.get("author",""))}</text>')
        svgs.append(f'<text x="{sb_x + 10}" y="{H - border_w - 8}" font-size="9" '
                    f'fill="{p.fg2}" font-family="{mono}" opacity="0.5">'
                    f'navetteinfo.fr</text>')

        # ── Body ──────────────────────────────────────────────────────────────
        body_x = PAD + border_w
        body_y = HEADER_H + border_w + 10
        body_w = sb_x - body_x - PAD

        renderer = BlockRenderer(p, self.doc['theme'])
        cur_y = body_y
        for block in self.blocks:
            if block['type'] == 'heading' and block.get('level') == 1:
                continue
            if cur_y >= H - border_w - 20:
                break
            svg_b, bh = renderer.render_block(block, body_x, cur_y, body_w)
            if svg_b:
                svgs.append(svg_b)
            cur_y += bh

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
