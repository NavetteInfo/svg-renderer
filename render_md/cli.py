import click
import os
import glob
from . import render_file, render
from .templates import TEMPLATE_MAP


@click.command()
@click.argument('input_path', required=False)
@click.option('--output', '-o', default=None, help='Output SVG path or directory')
@click.option('--theme', '-t', default=None,
              help='Force theme: reseau|cyber|code|ia|geek|travail|sante')
@click.option('--template', default=None,
              help='Force template: TPL-01 through TPL-12')
@click.option('--seed', '-s', default=0, type=int,
              help='Variety seed for template rotation (default: 0)')
@click.option('--batch', '-b', is_flag=True,
              help='Process all .md files in the input directory')
@click.option('--embed-fonts', 'embed_fonts', is_flag=True,
              help='Embed Inter + JetBrains Mono fonts as base64 (offline-safe)')
@click.option('--list-templates', 'list_tpl', is_flag=True,
              help='Generate HTML gallery of all templates and open it')
@click.option('--gallery', 'gallery_path', default=None,
              help='Path for the HTML gallery file (default: gallery.html)')
def cli(input_path, output, theme, template, seed, batch, embed_fonts, list_tpl, gallery_path):
    """Render Markdown tutorials to rich SVG visuals.\n
    \b
    Examples:
      render-md tutorial.md
      render-md tutorial.md --theme cyber --template TPL-01
      render-md tutorial.md --seed 2
      render-md ./tutorials/ --batch --output ./svg/
      render-md --list-templates
      render-md --list-templates --gallery /tmp/preview.html
    """
    if list_tpl:
        _build_gallery(gallery_path or 'gallery.html')
        return

    if not input_path:
        click.echo(click.get_current_context().get_help())
        return

    if batch or os.path.isdir(input_path):
        _batch(input_path, output, theme, template, seed, embed_fonts)
    else:
        _single(input_path, output, theme, template, seed, embed_fonts)


def _build_gallery(path: str):
    click.echo(f'Building gallery ({len(TEMPLATE_MAP)} templates)…')
    from .gallery import generate_gallery
    out = generate_gallery(path)
    size = os.path.getsize(out)
    click.echo(f'Gallery written → {out} ({size // 1024} KB)')


def _single(input_path, output, theme, template, seed, embed_fonts):
    click.echo(f'  Rendering {input_path}…', nl=False)
    try:
        out = render_file(input_path, output=output, template_id=template,
                          theme=theme, seed=seed, embed_fonts=embed_fonts)
        size = os.path.getsize(out)
        click.echo(f' → {out} ({size // 1024} KB)')
    except Exception as e:
        click.echo(f' ERROR: {e}', err=True)
        raise


def _batch(dir_path, output_dir, theme, template, seed_start, embed_fonts):
    md_files = sorted(set(
        glob.glob(os.path.join(dir_path, '**/*.md'), recursive=True) +
        glob.glob(os.path.join(dir_path, '*.md'))
    ))
    if not md_files:
        click.echo('No .md files found.', err=True)
        return
    click.echo(f'Found {len(md_files)} file(s)…')
    for i, path in enumerate(md_files):
        seed = seed_start + i
        out = None
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            base = os.path.splitext(os.path.basename(path))[0]
            out = os.path.join(output_dir, base + '.svg')
        _single(path, out, theme, template, seed, embed_fonts)
