"""TPL-06 — Infographie verticale.
Idéal pour : Santé, bien-être, guides étape par étape."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS, ICONS


HEADER_H = 110


def _sections(blocks):
    """Return list of (heading_block | None, content_blocks)."""
    result = []
    cur_head = None
    cur_body = []
    for b in blocks:
        if b['type'] == 'heading' and b['level'] in (1, 2):
            if cur_head or cur_body:
                result.append((cur_head, cur_body))
            cur_head = b
            cur_body = []
        else:
            cur_body.append(b)
    if cur_head or cur_body:
        result.append((cur_head, cur_body))
    return result


class Template06Infographie(BaseTemplate):
    """Numbered steps infographic with large icons and flow lines."""

    def render(self) -> str:
        p = self.palette
        W, H = self.WIDTH, self.HEIGHT
        PAD = self.PADDING
        defs_parts, svgs = [], []
        sans = 'Inter, system-ui, -apple-system, sans-serif'
        STEP_COL = 80  # width of the left number column
        BODY_X = STEP_COL + PAD + 16

        # ── Background ────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('bg_g', '0', '0', '0', '1', [
            ('0%', p.bg, 1.0), ('100%', p.bg2, 1.0),
        ]))
        svgs.append(f'<rect width="{W}" height="{H}" fill="url(#bg_g)"/>')
        # Subtle vertical stripe
        svgs.append(f'<rect x="{STEP_COL + PAD // 2 - 1}" y="0" width="2" height="{H}" '
                    f'fill="{p.accent}" opacity="0.15"/>')

        # ── Header: centered title ─────────────────────────────────────────────
        defs_parts.append(linear_gradient('hdr_g', '0', '0', '1', '1', [
            ('0%', p.accent, 0.9), ('100%', p.accent2, 0.6),
        ]))
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="url(#hdr_g)"/>')

        # Centered icon
        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', W // 2 - 22, 14, 44))

        title = self.doc.get('title', 'Sans titre')
        svg_t, _ = svg_text_block(title, W // 2, 72, W - PAD * 4, 24, 'white',
                                  sans, '800', lh_factor=1.1)
        # Override x to center — use text-anchor middle
        svgs.append(f'<text x="{W // 2}" y="72" font-size="24" fill="white" '
                    f'font-family="{sans}" font-weight="800" text-anchor="middle" '
                    f'letter-spacing="-0.5">{_escape(title[:55])}</text>')

        # Sub-info
        meta = ' · '.join(x for x in [self.doc.get('author', ''), self.doc.get('date', '')] if x)
        if meta:
            svgs.append(f'<text x="{W // 2}" y="94" font-size="11" fill="white" '
                        f'font-family="{sans}" text-anchor="middle" opacity="0.7">'
                        f'{_escape(meta)}</text>')

        # Tags
        tags = self.doc.get('tags', [])
        if isinstance(tags, str):
            tags = [tags]
        tag_total_w = sum(len(t) * 6 + 14 + 6 for t in tags[:5])
        tag_x = W // 2 - tag_total_w // 2
        for tag in tags[:5]:
            tw = len(tag) * 6 + 14
            svgs.append(f'<rect x="{tag_x}" y="{HEADER_H - 22}" width="{tw}" height="16" '
                        f'fill="white" rx="8" opacity="0.15"/>')
            svgs.append(f'<text x="{tag_x + 7}" y="{HEADER_H - 10}" font-size="9" '
                        f'fill="white" font-family="{sans}">#{_escape(tag)}</text>')
            tag_x += tw + 6

        # ── Steps ─────────────────────────────────────────────────────────────
        secs = _sections([b for b in self.blocks
                          if not (b['type'] == 'heading' and b.get('level') == 1)])
        renderer = BlockRenderer(p, self.doc['theme'])
        body_w = W - BODY_X - PAD

        cur_y = HEADER_H + 16
        step_num = 0
        for head_block, content_blocks in secs:
            if cur_y >= H - 30:
                break

            if head_block and head_block['level'] == 2:
                step_num += 1
                # Number circle
                cx = STEP_COL // 2 + 8
                cy = cur_y + 22
                svgs.append(f'<circle cx="{cx}" cy="{cy}" r="20" fill="{p.accent}" opacity="0.15"/>')
                svgs.append(f'<circle cx="{cx}" cy="{cy}" r="14" fill="{p.accent}" opacity="0.8"/>')
                svgs.append(f'<text x="{cx}" y="{cy + 5}" font-size="14" fill="white" '
                             f'font-family="{sans}" font-weight="900" text-anchor="middle">'
                             f'{step_num}</text>')
                # Connector line to next step
                svgs.append(f'<line x1="{cx}" y1="{cy + 14}" x2="{cx}" y2="{cy + 60}" '
                             f'stroke="{p.accent}" stroke-width="2" opacity="0.15" '
                             f'stroke-dasharray="4,4"/>')
                # Section heading text
                head_text = head_block['text']
                svgs.append(f'<text x="{BODY_X}" y="{cur_y + 28}" font-size="19" '
                             f'fill="{p.heading}" font-family="{sans}" font-weight="800" '
                             f'letter-spacing="-0.3">{_escape(head_text[:55])}</text>')
                # Accent underline
                svgs.append(f'<rect x="{BODY_X}" y="{cur_y + 34}" width="40" height="2" '
                             f'fill="{p.accent}" rx="1" opacity="0.6"/>')
                cur_y += 44

            # Content blocks
            for block in content_blocks:
                if cur_y >= H - 24:
                    break
                svg_b, bh = renderer.render_block(block, BODY_X, cur_y, body_w)
                if svg_b:
                    svgs.append(svg_b)
                cur_y += bh

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<text x="{W - PAD}" y="{H - 6}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
