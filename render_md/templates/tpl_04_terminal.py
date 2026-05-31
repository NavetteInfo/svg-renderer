"""TPL-04 — Terminal / Code-first.
Idéal pour : Code, Geek, scripts, CLI tutorials."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import rect, svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block


SIDEBAR_W = 260
HEADER_H = 56


class Template04Terminal(BaseTemplate):
    """Two-zone: narrow left panel (TOC/meta) + main terminal body."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts = []
        svgs = []

        mono = 'JetBrains Mono, Fira Code, Consolas, monospace'
        sans = 'Inter, system-ui, sans-serif'

        # ── Background: solid dark ────────────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{H}" fill="{p.bg}"/>')

        # ── Left panel ────────────────────────────────────────────────────────
        svgs.append(f'<rect width="{SIDEBAR_W}" height="{H}" fill="{p.bg2}" opacity="0.7"/>')
        svgs.append(f'<line x1="{SIDEBAR_W}" y1="0" x2="{SIDEBAR_W}" y2="{H}" '
                    f'stroke="{p.accent}" stroke-width="1" opacity="0.3"/>')

        # Dot grid on sidebar
        svgs.append(self._dot_grid(0, 0, SIDEBAR_W, H, p.accent, spacing=20, opacity=0.08))

        # Terminal window chrome (fake macOS dots)
        dot_y = 22
        for i, col in enumerate(['#FF5F57', '#FFBD2E', '#28C840']):
            svgs.append(f'<circle cx="{16 + i * 20}" cy="{dot_y}" r="6" fill="{col}"/>')

        # Title bar
        title = self.doc.get('title', 'Sans titre')
        title_short = title[:28] + ('…' if len(title) > 28 else '')
        svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{dot_y + 5}" font-size="11" '
                    f'fill="{p.fg2}" font-family="{mono}" text-anchor="middle" opacity="0.7">'
                    f'{_escape(title_short)}</text>')

        # Prompt indicator
        prompt_y = dot_y + 28
        svgs.append(f'<text x="12" y="{prompt_y}" font-size="13" fill="{p.accent}" '
                    f'font-family="{mono}" font-weight="700">$</text>')
        svgs.append(f'<text x="26" y="{prompt_y}" font-size="13" fill="{p.code_fg}" '
                    f'font-family="{mono}">render-md</text>')

        # Theme badge
        theme_name = self.doc.get('theme', 'code').upper()
        svgs.append(f'<rect x="12" y="{prompt_y + 10}" width="{len(theme_name) * 8 + 16}" '
                    f'height="20" fill="{p.accent}" rx="3" opacity="0.2"/>')
        svgs.append(f'<text x="20" y="{prompt_y + 23}" font-size="10" fill="{p.accent}" '
                    f'font-family="{mono}" font-weight="700" letter-spacing="1">'
                    f'{_escape(theme_name)}</text>')

        # TOC from headings
        toc_y = prompt_y + 50
        svgs.append(f'<text x="12" y="{toc_y}" font-size="10" fill="{p.fg2}" '
                    f'font-family="{mono}" letter-spacing="2" opacity="0.6">// TABLE OF CONTENTS</text>')
        toc_y += 18
        headings = [b for b in self.blocks if b['type'] == 'heading' and b['level'] <= 3]
        for i, h in enumerate(headings[:14]):
            indent = (h['level'] - 1) * 10
            color = p.accent if h['level'] <= 2 else p.fg2
            weight = '700' if h['level'] <= 2 else 'normal'
            prefix = '>' if h['level'] == 1 else '–' if h['level'] == 2 else ' ·'
            label = h['text'][:30] + ('…' if len(h['text']) > 30 else '')
            svgs.append(f'<text x="{12 + indent}" y="{toc_y}" font-size="11" fill="{color}" '
                        f'font-family="{mono}" font-weight="{weight}" opacity="0.9">'
                        f'{_escape(prefix)} {_escape(label)}</text>')
            toc_y += 16
            if toc_y > H - 100:
                break

        # Level / author in sidebar footer
        level = self.doc.get('level', '')
        author = self.doc.get('author', '')
        date = self.doc.get('date', '')
        meta_y = H - 60
        if level:
            svgs.append(f'<text x="12" y="{meta_y}" font-size="10" fill="{p.accent}" '
                        f'font-family="{mono}">[{_escape(level)}]</text>')
        if author:
            svgs.append(f'<text x="12" y="{meta_y + 16}" font-size="10" fill="{p.fg2}" '
                        f'font-family="{mono}" opacity="0.7">{_escape(author)}</text>')
        if date:
            svgs.append(f'<text x="12" y="{meta_y + 30}" font-size="9" fill="{p.fg2}" '
                        f'font-family="{mono}" opacity="0.5">{_escape(date)}</text>')

        # NavetteInfo
        svgs.append(f'<text x="{SIDEBAR_W // 2}" y="{H - 10}" font-size="9" fill="{p.accent}" '
                    f'font-family="{mono}" text-anchor="middle" opacity="0.4">navetteinfo.fr</text>')

        # ── Header bar (main area) ─────────────────────────────────────────────
        hx = SIDEBAR_W
        svgs.append(f'<rect x="{hx}" y="0" width="{W - hx}" height="{HEADER_H}" '
                    f'fill="{p.bg2}" opacity="0.5"/>')
        svgs.append(f'<line x1="{hx}" y1="{HEADER_H}" x2="{W}" y2="{HEADER_H}" '
                    f'stroke="{p.border}" stroke-width="1"/>')

        # Accent dot pattern on header
        for i in range(20):
            dx = hx + 20 + i * 58
            if dx > W - 20:
                break
            svgs.append(f'<circle cx="{dx}" cy="{HEADER_H // 2}" r="2" '
                        f'fill="{p.accent}" opacity="0.15"/>')

        # Full title in header
        full_title = title[:70] + ('…' if len(title) > 70 else '')
        svgs.append(f'<text x="{hx + PAD}" y="{HEADER_H // 2 + 6}" font-size="16" '
                    f'fill="{p.heading}" font-family="{sans}" font-weight="800">'
                    f'{_escape(full_title)}</text>')

        # Tags in header right side
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = W - PAD
        for tag in reversed(tags[:4]):
            tw = len(tag) * 7 + 16
            tag_x -= tw + 6
            svgs.append(f'<rect x="{tag_x}" y="{HEADER_H // 2 - 10}" width="{tw}" height="18" '
                        f'fill="{p.accent}" rx="3" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 8}" y="{HEADER_H // 2 + 4}" font-size="10" '
                        f'fill="{p.accent}" font-family="{mono}">{_escape(tag)}</text>')

        # ── Main body ─────────────────────────────────────────────────────────
        body_x = hx + PAD
        body_y = HEADER_H + 20
        body_w = W - hx - PAD * 2
        renderer = BlockRenderer(p, self.doc['theme'])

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

        # ── Scan lines overlay ────────────────────────────────────────────────
        svgs.append(self._scan_lines(hx, 0, W - hx, H, p.fg, spacing=4, opacity=0.012))

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<line x1="{hx}" y1="{H - 20}" x2="{W}" y2="{H - 20}" '
                    f'stroke="{p.border}" stroke-width="0.5" opacity="0.4"/>')
        svgs.append(f'<text x="{hx + PAD}" y="{H - 6}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{mono}" opacity="0.4">navetteinfo.fr — {_escape(date)}</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
