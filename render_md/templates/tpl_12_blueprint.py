"""TPL-12 — Blueprint technique.
Idéal pour : Architecture réseau, infra, diagrammes système."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 100
GRID = 24


class Template12Blueprint(BaseTemplate):
    """Technical blueprint aesthetic — dark navy with grid and crosshairs."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        mono = 'JetBrains Mono, Fira Code, Consolas, monospace'
        sans = 'Inter, system-ui, sans-serif'

        # Blueprint colors
        BG = '#0A1628'
        GRID_C = '#1A3A5C'
        INK = '#4A9ECC'
        INK_BRIGHT = '#7EC8E3'
        INK_DIM = '#2A5F8C'
        WHITE = '#E8F4F8'

        svgs.append(f'<rect width="{W}" height="{H}" fill="{BG}"/>')

        # ── Blueprint grid ─────────────────────────────────────────────────────
        for xi in range(0, W + GRID, GRID):
            is_major = (xi // GRID) % 5 == 0
            op = '0.25' if is_major else '0.1'
            sw = '0.8' if is_major else '0.4'
            svgs.append(f'<line x1="{xi}" y1="0" x2="{xi}" y2="{H}" '
                        f'stroke="{GRID_C}" stroke-width="{sw}" opacity="{op}"/>')
        for yi in range(0, H + GRID, GRID):
            is_major = (yi // GRID) % 5 == 0
            op = '0.25' if is_major else '0.1'
            sw = '0.8' if is_major else '0.4'
            svgs.append(f'<line x1="0" y1="{yi}" x2="{W}" y2="{yi}" '
                        f'stroke="{GRID_C}" stroke-width="{sw}" opacity="{op}"/>')

        # ── Border / frame ─────────────────────────────────────────────────────
        FRAME = 16
        svgs.append(f'<rect x="{FRAME}" y="{FRAME}" width="{W - FRAME * 2}" '
                    f'height="{H - FRAME * 2}" fill="none" stroke="{INK}" '
                    f'stroke-width="1.5" opacity="0.6"/>')
        # Corner crosshairs
        for cx, cy in [(FRAME, FRAME), (W - FRAME, FRAME),
                       (FRAME, H - FRAME), (W - FRAME, H - FRAME)]:
            svgs.append(f'<circle cx="{cx}" cy="{cy}" r="4" fill="none" '
                        f'stroke="{INK_BRIGHT}" stroke-width="1.5"/>')
            svgs.append(f'<line x1="{cx - 12}" y1="{cy}" x2="{cx + 12}" y2="{cy}" '
                        f'stroke="{INK_BRIGHT}" stroke-width="1" opacity="0.6"/>')
            svgs.append(f'<line x1="{cx}" y1="{cy - 12}" x2="{cx}" y2="{cy + 12}" '
                        f'stroke="{INK_BRIGHT}" stroke-width="1" opacity="0.6"/>')

        # ── Title block (top header) ───────────────────────────────────────────
        svgs.append(f'<rect x="{FRAME}" y="{FRAME}" width="{W - FRAME * 2}" height="{HEADER_H}" '
                    f'fill="{GRID_C}" opacity="0.5"/>')
        svgs.append(f'<line x1="{FRAME}" y1="{FRAME + HEADER_H}" '
                    f'x2="{W - FRAME}" y2="{FRAME + HEADER_H}" '
                    f'stroke="{INK}" stroke-width="1.5" opacity="0.7"/>')

        # Title block internal: left info + right ref
        title = self.doc.get('title', 'Blueprint')
        svgs.append(f'<text x="{FRAME + PAD - 10}" y="{FRAME + 28}" font-size="10" '
                    f'fill="{INK_DIM}" font-family="{mono}" letter-spacing="2">'
                    f'DOCUMENT TECHNIQUE // NAVETTEINFO</text>')
        svgs.append(f'<text x="{FRAME + PAD - 10}" y="{FRAME + 56}" font-size="26" '
                    f'fill="{INK_BRIGHT}" font-family="{mono}" font-weight="700" '
                    f'letter-spacing="-1">{_escape(title[:55])}</text>')

        meta = ' · '.join(x for x in [self.doc.get('author',''), self.doc.get('date','')] if x)
        if meta:
            svgs.append(f'<text x="{FRAME + PAD - 10}" y="{FRAME + 76}" font-size="11" '
                        f'fill="{INK_DIM}" font-family="{mono}">{_escape(meta)}</text>')

        # Right info block
        info_x = W - FRAME - 200
        svgs.append(f'<rect x="{info_x}" y="{FRAME}" width="200" height="{HEADER_H}" '
                    f'fill="{INK}" opacity="0.06"/>')
        svgs.append(f'<line x1="{info_x}" y1="{FRAME}" x2="{info_x}" y2="{FRAME + HEADER_H}" '
                    f'stroke="{INK}" stroke-width="1" opacity="0.4"/>')

        icon_name = THEME_ICONS.get(self.doc['theme'], 'compass')
        svgs.append(icon_svg_inline(icon_name, INK_BRIGHT, info_x + 10, FRAME + 10, 32))

        level = self.doc.get('level', 'intermediaire')
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        svgs.append(f'<text x="{info_x + 50}" y="{FRAME + 30}" font-size="10" '
                    f'fill="{INK}" font-family="{mono}">[{_escape(level)}]</text>')
        for ti, tag in enumerate(tags[:4]):
            svgs.append(f'<text x="{info_x + 10}" y="{FRAME + 55 + ti * 14}" '
                        f'font-size="9" fill="{INK_DIM}" font-family="{mono}">'
                        f'# {_escape(tag)}</text>')

        # ── Left sidebar: TOC ─────────────────────────────────────────────────
        SB_W = 200
        sb_x = FRAME
        body_x = FRAME + SB_W + 16
        svgs.append(f'<line x1="{sb_x + SB_W}" y1="{FRAME + HEADER_H}" '
                    f'x2="{sb_x + SB_W}" y2="{H - FRAME}" '
                    f'stroke="{INK}" stroke-width="1" opacity="0.3"/>')

        toc_y = FRAME + HEADER_H + 20
        svgs.append(f'<text x="{sb_x + 8}" y="{toc_y}" font-size="9" fill="{INK}" '
                    f'font-family="{mono}" letter-spacing="2" opacity="0.7">TABLE DES MATIÈRES</text>')
        svgs.append(f'<line x1="{sb_x + 8}" y1="{toc_y + 5}" x2="{sb_x + SB_W - 8}" '
                    f'y2="{toc_y + 5}" stroke="{INK}" stroke-width="0.5" opacity="0.3"/>')
        toc_y += 18
        sec_num = 0
        for block in self.blocks:
            if block['type'] == 'heading' and block['level'] == 2:
                sec_num += 1
                label = block['text'][:24] + ('…' if len(block['text']) > 24 else '')
                svgs.append(f'<text x="{sb_x + 8}" y="{toc_y}" font-size="10" '
                             f'fill="{INK_BRIGHT}" font-family="{mono}" font-weight="700">'
                             f'{sec_num:02d} {_escape(label)}</text>')
                toc_y += 18
            elif block['type'] == 'heading' and block['level'] == 3:
                label = block['text'][:22] + ('…' if len(block['text']) > 22 else '')
                svgs.append(f'<text x="{sb_x + 16}" y="{toc_y}" font-size="9" '
                             f'fill="{INK_DIM}" font-family="{mono}">·· {_escape(label)}</text>')
                toc_y += 14
            if toc_y > H - FRAME - 50:
                break

        # Status indicators
        status_y = H - FRAME - 40
        for label, color in [('DRAFT', INK_DIM), ('TECH', INK), ('PUBLIC', INK_BRIGHT)]:
            svgs.append(f'<rect x="{sb_x + 8}" y="{status_y}" width="50" height="14" '
                        f'fill="{color}" rx="2" opacity="0.12"/>')
            svgs.append(f'<text x="{sb_x + 33}" y="{status_y + 10}" font-size="8" '
                        f'fill="{color}" font-family="{mono}" text-anchor="middle" '
                        f'letter-spacing="1">{label}</text>')
            status_y += 18

        # ── Body ──────────────────────────────────────────────────────────────
        body_w = W - body_x - FRAME - PAD // 2
        body_y = FRAME + HEADER_H + 12

        # Override BlockRenderer colors for blueprint feel
        from ..theme import get_palette
        bp = get_palette('reseau')  # use reseau palette for blueprint colors
        bp.bg = BG
        bp.bg2 = GRID_C
        bp.fg = WHITE
        bp.fg2 = INK
        bp.accent = INK_BRIGHT
        bp.accent2 = INK
        bp.heading = INK_BRIGHT
        bp.code_bg = '#071221'
        bp.code_fg = INK_BRIGHT
        bp.border = INK_DIM + '80'
        bp.table_alt = GRID_C

        renderer = BlockRenderer(bp, self.doc['theme'])
        cur_y = body_y
        for block in self.blocks:
            if block['type'] == 'heading' and block.get('level') == 1:
                continue
            if cur_y >= H - FRAME - 20:
                break
            svg_b, bh = renderer.render_block(block, body_x, cur_y, body_w)
            if svg_b:
                svgs.append(svg_b)
            cur_y += bh

        # ── Bottom info strip ─────────────────────────────────────────────────
        strip_y = H - FRAME - 22
        svgs.append(f'<line x1="{FRAME}" y1="{strip_y}" x2="{W - FRAME}" y2="{strip_y}" '
                    f'stroke="{INK}" stroke-width="0.5" opacity="0.4"/>')
        svgs.append(f'<text x="{FRAME + 8}" y="{H - FRAME - 6}" font-size="9" '
                    f'fill="{INK_DIM}" font-family="{mono}">NAVETTEINFO.FR</text>')
        svgs.append(f'<text x="{W // 2}" y="{H - FRAME - 6}" font-size="9" '
                    f'fill="{INK_DIM}" font-family="{mono}" text-anchor="middle">'
                    f'{_escape(title[:50])}</text>')
        svgs.append(f'<text x="{W - FRAME - 8}" y="{H - FRAME - 6}" font-size="9" '
                    f'fill="{INK_DIM}" font-family="{mono}" text-anchor="end">'
                    f'REV 1.0 — {self.doc.get("date","2026")}</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
