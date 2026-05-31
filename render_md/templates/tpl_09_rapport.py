"""TPL-09 — Rapport professionnel épuré.
Idéal pour : Sécurité, conformité, documentation formelle."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 100
FOOTER_H = 28
LEFT_PAD = 72


class Template09Rapport(BaseTemplate):
    """Clean professional report — numbered sections, formal typography."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        sans = 'Inter, system-ui, -apple-system, sans-serif'

        # ── Background: clean white/light ─────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{H}" fill="{p.bg}"/>')

        # ── Header band ───────────────────────────────────────────────────────
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="{p.bg}"/>')
        # Top accent bar
        svgs.append(f'<rect width="{W}" height="6" fill="{p.accent}"/>')
        # Bottom rule
        svgs.append(f'<line x1="0" y1="{HEADER_H}" x2="{W}" y2="{HEADER_H}" '
                    f'stroke="{p.border}" stroke-width="1"/>')

        # Company logo area (left)
        svgs.append(f'<rect x="{PAD}" y="16" width="44" height="44" '
                    f'fill="{p.accent}" rx="4" opacity="0.12"/>')
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, p.accent, PAD + 8, 20, 36))

        # Title block (center-left)
        title = self.doc.get('title', 'Rapport')
        svgs.append(f'<text x="{PAD + 56}" y="36" font-size="22" fill="{p.fg}" '
                    f'font-family="{sans}" font-weight="800" letter-spacing="-0.3">'
                    f'{_escape(title[:65])}</text>')
        svgs.append(f'<text x="{PAD + 56}" y="54" font-size="12" fill="{p.fg2}" '
                    f'font-family="{sans}">NavetteInfo — Tutoriel technique</text>')

        # Meta block (right)
        meta_lines = [
            ('Date', self.doc.get('date', '')),
            ('Auteur', self.doc.get('author', '')),
            ('Niveau', self.doc.get('level', '').capitalize()),
        ]
        meta_x = W - PAD
        meta_y = 18
        for label, val in meta_lines:
            if val:
                svgs.append(f'<text x="{meta_x}" y="{meta_y}" font-size="10" fill="{p.fg2}" '
                             f'font-family="{sans}" text-anchor="end" '
                             f'font-weight="600">{_escape(label)}:</text>')
                svgs.append(f'<text x="{meta_x - 50}" y="{meta_y}" font-size="10" '
                             f'fill="{p.fg}" font-family="{sans}" text-anchor="end">'
                             f'{_escape(val)}</text>')
                meta_y += 18

        # Tags
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_x = PAD + 56
        for tag in tags[:6]:
            tw = len(tag) * 6 + 14
            svgs.append(f'<rect x="{tag_x}" y="{HEADER_H - 26}" width="{tw}" height="16" '
                        f'fill="{p.accent}" rx="3" opacity="0.12"/>')
            svgs.append(f'<text x="{tag_x + 7}" y="{HEADER_H - 14}" font-size="9" '
                        f'fill="{p.accent}" font-family="{sans}" font-weight="600">'
                        f'{_escape(tag)}</text>')
            tag_x += tw + 6

        # ── Left margin with section numbers ──────────────────────────────────
        svgs.append(f'<rect x="{PAD - 8}" y="{HEADER_H}" width="2" height="{H - HEADER_H - FOOTER_H}" '
                    f'fill="{p.border}" opacity="0.4"/>')

        # ── Body ──────────────────────────────────────────────────────────────
        body_x = LEFT_PAD
        body_y = HEADER_H + 18
        body_w = W - body_x - PAD

        renderer = BlockRenderer(p, self.doc['theme'])
        cur_y = body_y
        section_num = 0
        subsec_num = 0

        for block in self.blocks:
            if block['type'] == 'heading' and block.get('level') == 1:
                continue
            if cur_y >= H - FOOTER_H - 10:
                break

            # Inject section numbers in left margin
            if block['type'] == 'heading':
                if block['level'] == 2:
                    section_num += 1
                    subsec_num = 0
                    num_label = str(section_num)
                    num_color = p.accent
                    num_size = 14
                elif block['level'] == 3:
                    subsec_num += 1
                    num_label = f'{section_num}.{subsec_num}'
                    num_color = p.fg2
                    num_size = 11
                else:
                    num_label = ''
                    num_color = p.fg2
                    num_size = 10
                if num_label:
                    svgs.append(f'<text x="{PAD + 6}" y="{cur_y + 30}" font-size="{num_size}" '
                                 f'fill="{num_color}" font-family="{sans}" font-weight="700" '
                                 f'text-anchor="middle" opacity="0.7">{num_label}</text>')

            svg_b, bh = renderer.render_block(block, body_x, cur_y, body_w)
            if svg_b:
                svgs.append(svg_b)
            cur_y += bh

        # ── Footer ────────────────────────────────────────────────────────────
        footer_y = H - FOOTER_H
        svgs.append(f'<line x1="0" y1="{footer_y}" x2="{W}" y2="{footer_y}" '
                    f'stroke="{p.border}" stroke-width="1"/>')
        svgs.append(f'<rect x="0" y="{footer_y}" width="{W}" height="{FOOTER_H}" '
                    f'fill="{p.bg2}" opacity="0.5"/>')
        svgs.append(f'<text x="{PAD}" y="{footer_y + 18}" font-size="10" fill="{p.fg2}" '
                    f'font-family="{sans}">NavetteInfo — navetteinfo.fr</text>')
        svgs.append(f'<text x="{W // 2}" y="{footer_y + 18}" font-size="10" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="middle" '
                    f'opacity="0.5">{_escape(title[:60])}</text>')
        svgs.append(f'<text x="{W - PAD}" y="{footer_y + 18}" font-size="10" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.5">'
                    f'CONFIDENTIEL — Usage interne</text>')
        # Accent bottom bar
        svgs.append(f'<rect y="{H - 4}" width="{W}" height="4" fill="{p.accent}"/>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
