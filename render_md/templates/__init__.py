from .tpl_01_hero_dark import Template01HeroDark
from .tpl_02_two_col_light import Template02TwoColLight
from .tpl_03_magazine import Template03Magazine
from .tpl_04_terminal import Template04Terminal
from .tpl_05_cheatsheet import Template05Cheatsheet
from .tpl_06_infographie import Template06Infographie
from .tpl_07_sidebar_light import Template07SidebarLight
from .tpl_08_retro_neon import Template08RetroNeon
from .tpl_09_rapport import Template09Rapport
from .tpl_10_timeline import Template10Timeline
from .tpl_11_cards import Template11Cards
from .tpl_12_blueprint import Template12Blueprint

TEMPLATE_MAP = {
    'TPL-01': Template01HeroDark,
    'TPL-02': Template02TwoColLight,
    'TPL-03': Template03Magazine,
    'TPL-04': Template04Terminal,
    'TPL-05': Template05Cheatsheet,
    'TPL-06': Template06Infographie,
    'TPL-07': Template07SidebarLight,
    'TPL-08': Template08RetroNeon,
    'TPL-09': Template09Rapport,
    'TPL-10': Template10Timeline,
    'TPL-11': Template11Cards,
    'TPL-12': Template12Blueprint,
}

# theme → ordered list of templates (rotated by seed)
THEME_ROTATIONS = {
    'cyber':   ['TPL-01', 'TPL-09', 'TPL-08', 'TPL-04'],
    'ia':      ['TPL-03', 'TPL-11', 'TPL-01', 'TPL-10'],
    'code':    ['TPL-04', 'TPL-05', 'TPL-01', 'TPL-08'],
    'geek':    ['TPL-08', 'TPL-04', 'TPL-05', 'TPL-01'],
    'reseau':  ['TPL-02', 'TPL-12', 'TPL-07', 'TPL-10'],
    'travail': ['TPL-07', 'TPL-09', 'TPL-06', 'TPL-02'],
    'sante':   ['TPL-06', 'TPL-07', 'TPL-03', 'TPL-02'],
}


def get_template_class(template_id: str | None, theme: str, seed: int = 0):
    if template_id and template_id in TEMPLATE_MAP:
        return TEMPLATE_MAP[template_id]
    options = THEME_ROTATIONS.get(theme, ['TPL-01', 'TPL-04', 'TPL-07'])
    chosen = options[seed % len(options)]
    return TEMPLATE_MAP[chosen]
