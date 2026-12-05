"""Converte o .docx original (via pandoc -> HTML) em blocos de HTML diagramável.
Nenhum texto do autor é reescrito. Correções de grafia e dúvidas vão para LOG."""
import re, html as H
from bs4 import BeautifulSoup, NavigableString
import pyphen

hy = pyphen.Pyphen(lang='pt_BR')
SHY = "\u00ad"
LOG = []   # (tipo, trecho, nota)

def hyph(s):
    parts = re.split(r'(<[^>]+>|&[a-z#0-9]+;)', s)
    out = []
    for p in parts:
        if p.startswith('<') or p.startswith('&'):
            out.append(p); continue
        out.append(re.sub(r'[A-Za-zÀ-ÿ]{7,}', lambda m: hy.inserted(m.group(0), SHY), p))
    return "".join(out)

def nb(s):
    s = re.sub(r'(?<![\w<;&])([aeoAEO]) (?=\S)', '\\1\u00a0', s)
    s = re.sub(r'(\d) (milh|mil|anos|%)', '\\1\u00a0\\2', s)
    return s

def T(s): return hyph(nb(s))

SRC = BeautifulSoup(open('src/o.html', encoding='utf-8').read(), 'lxml')
EL = [e for e in SRC.body.children if getattr(e, 'name', None)]

# ---------- utilidades de texto ----------
def inner(e):
    return "".join(str(c) for c in e.children)

def clean(s):
    s = s.replace('\u200b', '')
    s = re.sub(r'<span class="mark">(.*?)</span>', r'<mark>\1</mark>', s, flags=re.S)
    s = s.replace('</mark> <mark>', ' ')
    return s

def txt(e):
    return e.get_text(' ', strip=True).replace('\u200b', '')

def ih(e):  # html interno limpo, com hifenização
    return T(clean(inner(e)))

NOMES_EXCECAO = {
 "Duplo Diamante","Teoria da Mudança","Índice de Desenvolvimento Sustentável das Cidades",
 "Saúde Digital SP","Ciclo Saúde e Proteção Social","Simulador Realístico de Empatia Etária",
 "Centro de Referência do Idoso da Zona Norte","Rede SUS","Centro de Convivência",
 "Observatório de Saúde Urbana e Mudanças Climáticas","Agenda Cultural e de Formação",
 "Framework de Acessibilidade Digital","Serviços e Moradias","Meta do Hub no Ano 3",
 "Longevity Score Territorial","Quatro linhas","Estatuto da Cidade","Cidade Funcional",
 "Fundo da Pessoa Idosa","Cidade amiga da pessoa idosa","MIT Media Lab",
 "Rede Nacional de Dados em Saúde","Política Nacional","Material Padronizado","São Caetano do Sul",
}
def colore_nomes(h):
    def f(m):
        t = re.sub(r'<[^>]+>', '', m.group(1)).replace(SHY, '').strip()
        w = t.split()
        if 2 <= len(w) <= 5 and t not in NOMES_EXCECAO and \
           all((x[0].isupper() or x in ('de','da','do','dos','das','e')) for x in w) and \
           not re.search(r'\d|[:?!,.;]', t) and w[0] not in ('Observatório','Agenda','Framework','Centro','Meta','Índice','Ciclo','Rede','Saúde','Teoria','Duplo','Simulador','Cidade','Mesa','Eixo','Programa','Plano','Fundo','Estatuto','Política','Longevity'):
            return f'<strong class="nm">{m.group(1)}</strong>'
        return m.group(0)
    return re.sub(r'<strong>(.*?)</strong>', f, h, flags=re.S)

# ---------- caixas ----------
def box_ps(tbl):
    th = tbl.find('th')
    return [p for p in th.find_all('p', recursive=False)] if th.find('p') else [th]

def kind_of(first):
    t = first.upper()
    for k, key in (('frase','FRASE COM'),('pergunta','PERGUNTA'),('cards','CARDS NUMERADOS'),
                   ('checks','LISTA COM CHECKS'),('numeros','NÚMEROS GRANDES'),('icones','LISTA COM ÍCONES'),
                   ('fluxo','DIAGRAMA DE FLUXO'),('linha','LINHA DO TEMPO'),('cardsd','CARDS DESTAQUE'),
                   ('fecha','FRASE DE FECHAMENTO'),('meta','DESTAQUE>')):
        if key in t: return k
    return 'frase' if 'DESTAQUE' in t else 'pergunta'

def tag_re(s): return re.sub(r'^[<\s]*(DESTAQUE\s*[·]?\s*)?', '', s)

def split_attr(h):
    """separa citação e atribuição (" — Nome")."""
    plain = re.sub(r'<[^>]+>', '', h)
    parts = re.split(r'\s[—–]\s', h)
    if len(parts) >= 2:
        last = re.sub(r'<[^>]+>', '', parts[-1]).strip()
        if len(last) < 85 and not last.endswith('.') and \
           (last[:1].isupper() or last.startswith(('relato','pacientes'))):
            return " — ".join(parts[:-1]), parts[-1]
    return h, ""

def fix_typos(h):
    for a, b, n in ((r"1 bservatório", "1 Observatório", "faltava o O inicial em 'Observatório' (Eixo 4)"),
                    (r"\bpresentou\b", "apresentou", "'presentou' corrigido para 'apresentou' (Eixo 1, Luciano Zuffo)"),
                    (r"\boficinais culturais", "oficinas culturais", "'oficinais' corrigido para 'oficinas' (Mesa 1, Ana Maeda)")):
        if re.search(a, h):
            h = re.sub(a, b, h); LOG.append(("grafia", a, n))
    return h

def render_box(kind, ps, extra_title=None):
    """ps: lista de elementos <p> (sem o rótulo). Retorna html."""
    hs = [fix_typos(colore_nomes(clean(inner(p)))) for p in ps]
    pl = [txt(p) for p in ps]
    if kind == 'frase' or kind == 'fecha':
        q, at = split_attr(hs[0] if len(hs) == 1 else " ".join(hs))
        at = f'<div class="at">{at.strip()}</div>' if at else ''
        cls = 'quote fim' if kind == 'fecha' else 'quote'
        return f'<aside class="{cls}"><div class="qm">“</div><div class="qt">{T(q)}</div>{at}</aside>'
    if kind == 'pergunta':
        lab, rest = hs[0], hs[1:]
        return f'<aside class="perg"><div class="pl">{lab}</div><div class="pt">{T(" ".join(rest))}</div></aside>' if rest else f'<aside class="perg"><div class="pt">{T(lab)}</div></aside>'
    if kind == 'numeros':
        title = ''
        items = []
        for h in hs:
            m = re.match(r'<strong>(.*?)</strong>(.*)', h, flags=re.S)
            if m: items.append((m.group(1), m.group(2).strip()))
            else: title = h
        cells = "".join(f'<div class="bn"><b>{a}</b><span>{T(b)}</span></div>' for a, b in items)
        t = f'<div class="bt">{T(title)}</div>' if title else ''
        return f'<aside class="nums">{t}<div class="ng">{cells}</div></aside>'
    if kind in ('checks', 'icones'):
        title = ''; items = []
        for h in hs:
            plain = re.sub(r'<[^>]+>', '', h).strip()
            if plain[:1] in '✓•':
                h2 = re.sub(r'^(<strong>)?\s*[✓•]\s*(</strong>)?\s*', '', h)
                h2 = re.sub(r'^<strong>\s*([^<]*?)</strong>', r'<strong>\1</strong>', h2) if h2.startswith('<strong>') else h2
                # "✓ Alcance (Reach): ..." vinha toda em negrito até o parêntese
                items.append(h2)
            else: title = h
        lis = "".join(f'<li>{T(i)}</li>' for i in items)
        t = f'<div class="bt">{T(title)}</div>' if title else ''
        return f'<aside class="chk {kind}">{t}<ul>{lis}</ul></aside>'
    if kind == 'fluxo':
        title = hs[0] if len(hs) > 1 else ''; steps = re.split(r'\s*→\s*', re.sub(r'<[^>]+>', '', hs[-1]))
        st = "".join(f'<div class="fl">{T(s)}</div>' for s in steps)
        tt = f'<div class="bt">{T(title)}</div>' if title else ''
        return f'<aside class="flux">{tt}<div class="fr">{st}</div></aside>'
    if kind == 'linha':
        title = hs[0]; rows = []
        for h in hs[1:]:
            m = re.match(r'<strong>\s*●\s*(.*?)</strong>\s*·\s*(.*)', h, flags=re.S)
            if m: rows.append((m.group(1), m.group(2)))
        li = "".join(f'<div class="tr"><b>{d}</b><span>{T(x)}</span></div>' for d, x in rows)
        return f'<aside class="tline"><div class="bt">{T(title)}</div>{li}</aside>'
    if kind == 'cardsd':
        items = []
        for h in hs:
            m = re.match(r'<strong>\s*✓\s*(.*?)\s*\|?\s*</strong>\s*\|?\s*(.*)', h, flags=re.S)
            if m: items.append((m.group(1).rstrip(' |'), m.group(2).lstrip('| ').strip()))
        c = "".join(f'<div class="cd"><b>{a}</b><span>{T(b)}</span></div>' for a, b in items)
        return f'<aside class="cdd">{c}</aside>'
    if kind == 'meta':
        return f'<aside class="meta">{T(" ".join(hs))}</aside>'
    if kind == 'cards':
        title = ''; cards = []
        for h in hs:
            plain = re.sub(r'<[^>]+>', '', h).strip()
            m = re.match(r'^(<strong>)?\s*(\d)\s+(.*)', h, flags=re.S)
            if m and re.match(r'\d\s', plain):
                body = re.sub(r'^(<strong>)?\s*\d\s+', r'\1', h, count=1)
                cards.append([m.group(2), body, []])
            elif cards: cards[-1][2].append(h)
            else: title = h
        foot = ''
        if len(cards) > 1 and all(not c[2] for c in cards[:-1]) and cards[-1][2]:
            foot = f'<div class="cf">{T(" ".join(cards[-1][2]))}</div>'; cards[-1][2] = []
        out = ""
        for n, t, bd in cards:
            if bd:
                out += f'<div class="cr"><i>{n}</i><div><b>{T(t)}</b>{"".join(f"<p>{T(x)}</p>" for x in bd)}</div></div>'
            else:
                out += f'<div class="cr s"><i>{n}</i><div>{T(t)}</div></div>'
        tt = f'<div class="bt">{T(title)}</div>' if title else ''
        return f'<aside class="cards">{tt}{out}{foot}</aside>'
    return ''

# ---------- pré-passe: transforma <p> soltos de "DESTAQUE" em caixas ----------
def collect_boxes(els):
    out = []; i = 0
    while i < len(els):
        e = els[i]
        t = txt(e) if e.name == 'p' else ''
        if e.name == 'p' and re.match(r'^<?\s*DESTAQUE\s*·', t, flags=re.I):
            k = kind_of(t); ps = []
            j = i + 1
            if k == 'checks':
                while j < len(els) and els[j].name == 'p' and (not ps or txt(els[j]).startswith('✓')):
                    ps.append(els[j]); j += 1
            else:
                ps.append(els[j]); j += 1
            out.append(('box', k, ps)); i = j; continue
        if e.name == 'table':
            tbl_ps = box_ps(e)
            if len(e.find_all('tr')) >= 3 and len(e.find_all('tr')[0].find_all(['th', 'td'])) == 4:
                out.append(('roadmap', e)); i += 1; continue
            first = txt(tbl_ps[0])
            if re.match(r'^[<\s]*(DESTAQUE|CARDS|DIAGRAMA|Destaque|CARDS DESTAQUE)', first) or first.startswith('<'):
                k = kind_of(first)
                if k == 'meta' or 'Destaque' == tag_re(first).strip('<> '): k = 'meta'
                out.append(('box', k, tbl_ps[1:]))
            else:  # PERGUNTA ... ou A PERGUNTA QUE MOVE O HUB
                out.append(('box', 'pergunta', tbl_ps))
            i += 1; continue
        out.append(('el', e)); i += 1
    return out

ITEMS = collect_boxes(EL)

if __name__ == '__main__':
    for n, it in enumerate(ITEMS):
        if it[0] == 'box': print(n, 'BOX', it[1], [txt(p)[:40] for p in it[2]][:3])
        elif it[0] == 'roadmap': print(n, 'ROADMAP')
        else:
            e = it[1]; print(n, e.name, txt(e)[:70])
