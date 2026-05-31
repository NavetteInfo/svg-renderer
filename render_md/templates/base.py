"""Base template class — all templates inherit from this."""
from abc import ABC, abstractmethod
from ..parser import parse_document
from ..theme import get_palette, Palette
from ..svg_utils import svg_root


class BaseTemplate(ABC):
    WIDTH: int = 1200
    HEIGHT: int = 850
    PADDING: int = 48

    def __init__(self, doc: dict):
        self.doc = doc
        self.palette = get_palette(doc['theme'])
        self.blocks = doc['blocks']

    @abstractmethod
    def render(self) -> str:
        """Return complete SVG string."""
        ...

    def save(self, path: str):
        svg = self.render()
        with open(path, 'w', encoding='utf-8') as f:
            f.write(svg)

    # ── Shared helpers ────────────────────────────────────────────────────────

    def _noise_filter(self, fid: str = 'noise') -> str:
        return (f'<filter id="{fid}"><feTurbulence type="fractalNoise" '
                f'baseFrequency="0.65" numOctaves="3" stitchTiles="stitch"/>'
                f'<feColorMatrix type="saturate" values="0"/>'
                f'<feBlend in="SourceGraphic" mode="multiply"/></filter>')

    def _scan_lines(self, x, y, w, h, color, spacing=4, opacity=0.04) -> str:
        lines = []
        yy = y
        while yy < y + h:
            lines.append(f'<line x1="{x}" y1="{yy}" x2="{x+w}" y2="{yy}" '
                         f'stroke="{color}" stroke-width="1" opacity="{opacity}"/>')
            yy += spacing
        return '\n'.join(lines)

    def _dot_grid(self, x, y, w, h, color, spacing=24, opacity=0.12) -> str:
        dots = []
        xi = x + spacing
        while xi < x + w:
            yi = y + spacing
            while yi < y + h:
                dots.append(f'<circle cx="{xi}" cy="{yi}" r="1" '
                            f'fill="{color}" opacity="{opacity}"/>')
                yi += spacing
            xi += spacing
        return '\n'.join(dots)

    def _corner_decoration(self, x, y, size, color, opacity=0.3) -> str:
        return (f'<rect x="{x}" y="{y}" width="{size}" height="3" '
                f'fill="{color}" opacity="{opacity}"/>'
                f'<rect x="{x}" y="{y}" width="3" height="{size}" '
                f'fill="{color}" opacity="{opacity}"/>')
