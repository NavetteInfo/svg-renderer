"""Font embedding: download, subset, and base64-encode web fonts for SVG.

Cache location: ~/.cache/svg-renderer/fonts/
First call downloads fonts from Google Fonts CDN; subsequent calls use the cache.
"""
import base64
import hashlib
import os
import urllib.request
from pathlib import Path
from io import BytesIO

CACHE_DIR = Path.home() / '.cache' / 'svg-renderer' / 'fonts'

# Google Fonts CSS2 API — returns CSS with woff2 URLs we then fetch
_FONT_CSS_URLS = {
    'Inter': 'https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700;900&display=swap',
    'JetBrainsMono': 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&display=swap',
}

# Minimal Latin subset unicode ranges
_SUBSET_UNICODES = list(range(0x20, 0x7F)) + list(range(0xC0, 0x180))


def _cache_path(name: str) -> Path:
    return CACHE_DIR / f'{name}.woff2'


_CHROME_UA = (
    'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 '
    '(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36'
)


def _fetch_url(url: str, headers: dict = None) -> bytes:
    req = urllib.request.Request(url, headers={
        'User-Agent': _CHROME_UA,
        **(headers or {}),
    })
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def _extract_woff2_url(css: str) -> str | None:
    """Extract first woff2 URL from a Google Fonts CSS response."""
    import re
    # Look for latin subset specifically
    # Find the last @font-face block for the 'latin' subset
    blocks = re.findall(r'/\* latin \*/.*?url\((https?://[^)]+\.woff2)\)', css, re.DOTALL)
    if blocks:
        return blocks[0]
    # Fallback: any woff2 URL
    urls = re.findall(r'url\((https?://[^)]+\.woff2)\)', css)
    return urls[0] if urls else None


def _download(name: str, css_url: str) -> bytes:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = _cache_path(name)
    if path.exists():
        return path.read_bytes()
    # Fetch the CSS to discover the actual woff2 URL
    css = _fetch_url(css_url).decode('utf-8')
    font_url = _extract_woff2_url(css)
    if not font_url:
        raise ValueError(f'No woff2 URL found in {css_url}')
    data = _fetch_url(font_url, {'Accept': 'application/font-woff2'})
    path.write_bytes(data)
    return data


def _subset_woff2(data: bytes, unicodes: list[int]) -> bytes:
    """Subset a woff2 font to only include specified unicode codepoints."""
    try:
        from fontTools.ttLib import TTFont
        from fontTools.subset import Subsetter, Options

        font = TTFont(BytesIO(data))
        opts = Options()
        opts.flavor = 'woff2'
        opts.desubroutinize = True
        opts.name_IDs = [1, 2, 4, 6]

        subs = Subsetter(options=opts)
        subs.populate(unicodes=unicodes)
        subs.subset(font)

        buf = BytesIO()
        font.save(buf)
        return buf.getvalue()
    except Exception:
        return data  # fallback: return unsub-set


def _to_b64(data: bytes) -> str:
    return base64.b64encode(data).decode('ascii')


def _font_css(name: str, css_name: str, data: bytes, weight: str = '400') -> str:
    b64 = _to_b64(data)
    return (f"@font-face {{\n"
            f"  font-family: '{css_name}';\n"
            f"  font-weight: {weight};\n"
            f"  font-style: normal;\n"
            f"  src: url('data:font/woff2;base64,{b64}') format('woff2');\n"
            f"}}\n")


def build_font_style(verbose: bool = False) -> str:
    """Download (or load from cache), subset and return an SVG <style> block."""
    parts = []
    for name, css_url in _FONT_CSS_URLS.items():
        css_name = name.replace('JetBrainsMono', 'JetBrains Mono')
        try:
            raw = _download(name, css_url)
            subsetted = _subset_woff2(raw, _SUBSET_UNICODES)
            parts.append(_font_css(name, css_name, subsetted))
            if verbose:
                print(f'  Font {css_name}: {len(subsetted)//1024} KB embedded')
        except Exception as e:
            if verbose:
                print(f'  Font {css_name}: SKIP ({e})')
    if not parts:
        return ''
    return f'<style>\n{"".join(parts)}</style>'


def is_cached() -> bool:
    return all(_cache_path(n).exists() for n in _FONT_CSS_URLS)
