import re
import mistune
from typing import Optional

THEME_KEYWORDS = {
    'reseau': ['réseau', 'network', 'tcp', 'udp', 'ip', 'dns', 'dhcp', 'http', 'vlan',
               'routeur', 'switch', 'firewall', 'osi', 'protocole', 'subnet', 'nmap',
               'wireshark', 'ping', 'traceroute', 'bgp', 'ospf', 'ethernet'],
    'cyber': ['cybersécurité', 'cyber', 'hacking', 'pentest', 'exploit', 'vulnérabilité',
              'sécurité', 'malware', 'phishing', 'ransomware', 'ctf', 'xss', 'injection',
              'cryptographie', 'chiffrement', 'metasploit', 'kali', 'burp', 'siem'],
    'code': ['python', 'javascript', 'typescript', 'bash', 'script', 'programmation',
             'fonction', 'classe', 'variable', 'algorithme', 'git', 'docker', 'api',
             'debug', 'développement', 'rust', 'golang', 'kubernetes', 'devops'],
    'ia': ['intelligence artificielle', 'machine learning', 'deep learning', 'neural',
           'llm', 'gpt', 'modèle', 'dataset', 'entraînement', 'inférence', 'prompt',
           'transformer', 'ia', 'ml', 'rag', 'embedding', 'vecteur'],
    'geek': ['geek', 'gaming', 'rétro', 'pixel', 'manga', 'anime', 'open source',
             'linux', 'terminal', 'hacker', 'arduino', 'raspberry', 'diy', 'vim',
             'emacs', 'arch', 'nerd'],
    'travail': ['productivité', 'management', 'projet', 'agile', 'scrum', 'kanban',
                'organisation', 'réunion', 'carrière', 'communication', 'équipe',
                'leadership', 'pomodoro', 'gtd', 'obsidian'],
    'sante': ['santé', 'nutrition', 'sport', 'bien-être', 'médecine', 'ergonomie',
              'sommeil', 'stress', 'burnout', 'posture', 'exercice', 'mental',
              'méditation', 'hygiène', 'alimentation'],
}

_ast_parser = mistune.create_markdown(renderer='ast', plugins=['table', 'strikethrough', 'task_lists'])


def parse_frontmatter(text: str) -> tuple[dict, str]:
    meta = {}
    if not text.startswith('---'):
        return meta, text
    end = text.find('\n---', 3)
    if end == -1:
        return meta, text
    fm_block = text[3:end].strip()
    body = text[end + 4:].lstrip('\n')
    for line in fm_block.splitlines():
        if ':' in line:
            k, _, v = line.partition(':')
            v = v.strip().strip('"\'')
            if v.startswith('[') and v.endswith(']'):
                v = [x.strip().strip('"\'') for x in v[1:-1].split(',')]
            meta[k.strip()] = v
    return meta, body


def detect_theme(title: str, content: str, frontmatter_theme: Optional[str] = None) -> str:
    if frontmatter_theme and frontmatter_theme in THEME_KEYWORDS:
        return frontmatter_theme
    text = (title + ' ' + content).lower()
    scores = {theme: sum(1 for kw in kws if kw in text)
              for theme, kws in THEME_KEYWORDS.items()}
    best = max(scores, key=scores.get)
    return best if scores[best] > 0 else 'code'


def _inline_text(children: list) -> str:
    """Flatten inline tokens to plain text."""
    parts = []
    for node in children:
        t = node.get('type', '')
        if t in ('text', 'codespan', 'softlinebreak', 'linebreak', 'softbreak'):
            parts.append(node.get('raw', ''))
        elif t == 'strong':
            parts.append(_inline_text(node.get('children', [])))
        elif t == 'emphasis':
            parts.append(_inline_text(node.get('children', [])))
        elif t == 'link':
            parts.append(_inline_text(node.get('children', [])))
        elif t == 'image':
            parts.append(node.get('attrs', {}).get('alt', '[img]'))
        elif 'children' in node:
            parts.append(_inline_text(node['children']))
        elif 'raw' in node:
            parts.append(node['raw'])
    return ''.join(parts).replace('  ', ' ').strip()


def _collect_blocks(ast_nodes: list) -> list:
    blocks = []
    for node in ast_nodes:
        t = node.get('type', '')

        if t == 'heading':
            level = node.get('attrs', {}).get('level', 1)
            text = _inline_text(node.get('children', []))
            blocks.append({'type': 'heading', 'level': level, 'text': text})

        elif t == 'paragraph':
            text = _inline_text(node.get('children', []))
            if text.strip():
                blocks.append({'type': 'paragraph', 'text': text})

        elif t == 'block_code':
            lang = (node.get('attrs') or {}).get('info', '') or ''
            blocks.append({'type': 'code', 'lang': lang.strip().split()[0] if lang.strip() else '',
                           'text': node.get('raw', '')})

        elif t == 'block_quote':
            inner = _collect_blocks(node.get('children', []))
            text_parts = [b['text'] for b in inner if 'text' in b]
            blocks.append({'type': 'blockquote', 'text': ' '.join(text_parts)})

        elif t == 'list':
            items = []
            for item in node.get('children', []):
                if item.get('type') == 'list_item':
                    item_text = ''
                    for child in item.get('children', []):
                        if child.get('type') == 'block_text':
                            item_text = _inline_text(child.get('children', []))
                        elif child.get('type') == 'paragraph':
                            item_text = _inline_text(child.get('children', []))
                        elif 'children' in child:
                            item_text = _inline_text(child.get('children', []))
                    if not item_text:
                        inner = _collect_blocks(item.get('children', []))
                        item_text = ' '.join(b.get('text', '') for b in inner if 'text' in b)
                    if item_text.strip():
                        items.append(item_text)
            ordered = node.get('attrs', {}).get('ordered', False)
            if items:
                blocks.append({'type': 'list', 'ordered': ordered, 'items': items})

        elif t == 'table':
            head = []
            rows = []
            for child in node.get('children', []):
                ct = child.get('type', '')
                if ct == 'table_head':
                    for row in child.get('children', []):
                        if row.get('type') == 'table_row':
                            head = [_inline_text(c.get('children', []))
                                    for c in row.get('children', [])]
                elif ct == 'table_body':
                    for row in child.get('children', []):
                        if row.get('type') == 'table_row':
                            rows.append([_inline_text(c.get('children', []))
                                         for c in row.get('children', [])])
            if head or rows:
                blocks.append({'type': 'table', 'head': head, 'rows': rows})

        elif t == 'thematic_break':
            blocks.append({'type': 'hr'})

        elif t == 'blank_line':
            pass  # skip

    return blocks


def parse_document(text: str) -> dict:
    meta, body = parse_frontmatter(text)
    ast = _ast_parser(body)
    blocks = _collect_blocks(ast)

    title = meta.get('title', '')
    if not title and blocks and blocks[0]['type'] == 'heading' and blocks[0]['level'] == 1:
        title = blocks[0]['text']

    theme = detect_theme(title, body, meta.get('theme'))

    return {
        'meta': meta,
        'title': title,
        'theme': theme,
        'level': meta.get('level', 'intermediaire'),
        'tags': meta.get('tags', []),
        'author': meta.get('author', ''),
        'date': meta.get('date', ''),
        'blocks': blocks,
    }
