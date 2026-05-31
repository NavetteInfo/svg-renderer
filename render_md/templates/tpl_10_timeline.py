"""TPL-10 — Timeline horizontale.
Idéal pour : historiques, évolutions technologiques, chronologies."""
from ..templates.base import BaseTemplate
from ..templates.block_renderer import BlockRenderer
from ..svg_utils import svg_root, linear_gradient
from ..layout import wrap_text, line_height, _escape, svg_text_block
from ..theme import icon_svg_inline, THEME_ICONS


HEADER_H = 80
TL_Y = 200       # Y position of the timeline bar
TL_H = 6        # timeline bar height
CARD_H = 160    # approximate height of each card below timeline


class Template10Timeline(BaseTemplate):
    """Horizontal timeline with section cards below."""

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
        svgs.append(self._dot_grid(0, 0, W, H, p.accent, spacing=24, opacity=0.06))

        # ── Header ────────────────────────────────────────────────────────────
        defs_parts.append(linear_gradient('hdr', '0', '0', '1', '0', [
            ('0%', p.accent, 1.0), ('100%', p.accent2, 0.5),
        ]))
        svgs.append(f'<rect width="{W}" height="{HEADER_H}" fill="url(#hdr)"/>')

        icon_name = THEME_ICONS.get(self.doc['theme'], 'info')
        svgs.append(icon_svg_inline(icon_name, 'white', W - PAD - 40, HEADER_H // 2 - 20, 40))

        title = self.doc.get('title', 'Sans titre')
        svgs.append(f'<text x="{PAD}" y="{HEADER_H // 2 - 4}" font-size="26" fill="white" '
                    f'font-family="{sans}" font-weight="800" letter-spacing="-0.5">'
                    f'{_escape(title[:65])}</text>')
        meta = ' · '.join(x for x in [self.doc.get('author',''), self.doc.get('date','')] if x)
        if meta:
            svgs.append(f'<text x="{PAD}" y="{HEADER_H // 2 + 16}" font-size="11" '
                        f'fill="white" font-family="{sans}" opacity="0.7">{_escape(meta)}</text>')

        # ── Extract H2 sections for timeline ──────────────────────────────────
        sections = []
        cur_sec = None
        for block in self.blocks:
            if block['type'] == 'heading' and block['level'] in (1, 2):
                if cur_sec and block['level'] == 2:
                    sections.append(cur_sec)
                if block['level'] == 2:
                    cur_sec = {'title': block['text'], 'blocks': []}
            elif cur_sec:
                cur_sec['blocks'].append(block)
        if cur_sec:
            sections.append(cur_sec)

        if not sections:
            # Fallback: treat all blocks as one section
            sections = [{'title': title, 'blocks': self.blocks}]

        n = len(sections)
        if n == 0:
            return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))

        # ── Timeline bar ──────────────────────────────────────────────────────
        tl_x_start = PAD + 20
        tl_x_end = W - PAD - 20
        tl_len = tl_x_end - tl_x_start

        # Background line
        svgs.append(f'<rect x="{tl_x_start}" y="{TL_Y}" width="{tl_len}" height="{TL_H}" '
                    f'fill="{p.border}" rx="3" opacity="0.4"/>')
        # Active line (partial gradient)
        defs_parts.append(linear_gradient('tl_g', '0', '0', '1', '0', [
            ('0%', p.accent, 1.0), ('100%', p.accent2, 0.8),
        ]))
        svgs.append(f'<rect x="{tl_x_start}" y="{TL_Y}" width="{tl_len}" height="{TL_H}" '
                    f'fill="url(#tl_g)" rx="3"/>')

        # Section nodes on timeline
        step = tl_len / max(n - 1, 1) if n > 1 else tl_len / 2
        renderer = BlockRenderer(p, self.doc['theme'], body_font_size=12)

        for i, sec in enumerate(sections[:9]):
            node_x = tl_x_start + (i * step if n > 1 else tl_len // 2)

            # Node circle
            svgs.append(f'<circle cx="{node_x:.0f}" cy="{TL_Y + TL_H // 2}" r="12" '
                        f'fill="{p.bg}" stroke="{p.accent}" stroke-width="3"/>')
            svgs.append(f'<text x="{node_x:.0f}" y="{TL_Y + TL_H // 2 + 5}" font-size="10" '
                        f'fill="{p.accent}" font-family="{sans}" font-weight="700" '
                        f'text-anchor="middle">{i + 1}</text>')

            # Section label above the timeline (alternating)
            label = sec['title'][:22] + ('…' if len(sec['title']) > 22 else '')
            label_y = TL_Y - 18 if i % 2 == 0 else TL_Y - 38
            svgs.append(f'<text x="{node_x:.0f}" y="{label_y}" font-size="11" '
                        f'fill="{p.heading}" font-family="{sans}" font-weight="700" '
                        f'text-anchor="middle">{_escape(label)}</text>')
            # Connector
            svgs.append(f'<line x1="{node_x:.0f}" y1="{label_y + 4}" '
                        f'x2="{node_x:.0f}" y2="{TL_Y}" '
                        f'stroke="{p.accent}" stroke-width="1" opacity="0.3"/>')

        # ── Content cards below timeline ───────────────────────────────────────
        body_top = TL_Y + TL_H + 28
        avail_w = W - PAD * 2
        cards_per_row = min(n, 4)
        card_w = avail_w // cards_per_row - 8
        TITLE_H = 32
        CARD_PAD = 10
        MAX_CARD_H = H - body_top - 20

        # Pre-compute card heights from content
        card_heights = []
        for sec in sections[:8]:
            h = TITLE_H + CARD_PAD
            for block in sec['blocks'][:3]:
                _, bh = renderer.render_block(block, 0, 0, card_w - 20)
                h += bh
                if h > MAX_CARD_H:
                    break
            card_heights.append(min(h + CARD_PAD, MAX_CARD_H))

        # Single-row layout: cap at cards_per_row, respect page height
        clip_id = 0
        for i, sec in enumerate(sections[:cards_per_row]):
            col = i % cards_per_row
            cx = PAD + col * (card_w + 8)
            cy = body_top
            card_h = card_heights[i]

            if cy + card_h > H - 20:
                break

            # ClipPath to contain content within card
            cpid = f'tl_card_{i}'
            defs_parts.append(
                f'<clipPath id="{cpid}">'
                f'<rect x="{cx}" y="{cy + 4}" width="{card_w}" height="{card_h - 4}"/>'
                f'</clipPath>'
            )

            # Card box
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{card_w}" height="{card_h}" '
                        f'fill="{p.bg2}" rx="8" stroke="{p.border}" stroke-width="1"/>')
            svgs.append(f'<rect x="{cx}" y="{cy}" width="{card_w}" height="4" '
                        f'fill="{p.accent}" rx="2" opacity="0.7"/>')

            # Card title
            svgs.append(f'<text x="{cx + 10}" y="{cy + 22}" font-size="12" '
                        f'fill="{p.accent}" font-family="{sans}" font-weight="700">'
                        f'{_escape(sec["title"][:32])}</text>')

            # Content clipped to card
            inner_svgs = []
            inner_y = cy + TITLE_H
            for block in sec['blocks'][:3]:
                if inner_y >= cy + card_h - CARD_PAD:
                    break
                svg_b, bh = renderer.render_block(block, cx + 10, inner_y, card_w - 20)
                if svg_b:
                    inner_svgs.append(svg_b)
                inner_y += bh
            if inner_svgs:
                svgs.append(f'<g clip-path="url(#{cpid})">')
                svgs.extend(inner_svgs)
                svgs.append('</g>')

        # ── Footer ────────────────────────────────────────────────────────────
        svgs.append(f'<text x="{W - PAD}" y="{H - 6}" font-size="9" fill="{p.fg2}" '
                    f'font-family="{sans}" text-anchor="end" opacity="0.4">'
                    f'navetteinfo.fr</text>')

        return svg_root(W, H, '\n'.join(svgs), '\n'.join(defs_parts))
