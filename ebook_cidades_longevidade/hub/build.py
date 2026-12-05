import re, subprocess, pathlib, sys, html as H
import fitz
from conv import *
import conv

D = pathlib.Path(__file__).parent
NOME = "Hub Cidades & Longevidade"

# ------------------------------------------------------------------ utilidades
def fixsp(h):
    h = re.sub(r'\s+(</strong>|</em>|</mark>)', r'\1 ', h)
    h = re.sub(r'(</strong>|</em>|</mark>)\s+([,.;:!?)])', r'\1\2', h)
    h = re.sub(r'(<strong>|<em>|<mark>)\s+', r' \1', h)
    return re.sub(r'  +', ' ', h)
conv_clean = conv.clean
conv.clean = lambda s: fixsp(conv_clean(s))

MARK = True
def mk(k): return f'<i class="mk">@@{k}@@</i>' if MARK else ''
def esc(s): return s

def P(e):  # parágrafo de corpo
    return f'<p>{colore_nomes(T(fix_typos(clean(inner(e)))))}</p>'

def plain(e): return txt(e)

def img_name(e):
    im = e.find('img')
    return re.search(r'(image\d+)', im['src']).group(1) if im else None

SKIP = ('<p.', '<COMPOR', '<BOXE', '<CARD', '<aplicar', '<compor', '<gráfico', '[Diagramação', '<gr')

# ------------------------------------------------------------------ gráfico (população 60+)
def grafico():
    vals = [("1900", "0,7", .7), ("1950", "2,2", 2.2), ("1980", "7", 7), ("2000", "15,2", 15.2),
            ("2026", "34", 34), ("2030", "41", 41), ("2040", "55", 55), ("2050", "66", 66)]
    W, Hh, base, top = 560, 118, 98, 12
    n = len(vals); bw = 34; gap = (W - n * bw) / n
    bars = ""
    for i, (a, l, v) in enumerate(vals):
        x = gap / 2 + i * (bw + gap); h = (v / 66) * (base - top - 14)
        bars += f'<rect x="{x:.1f}" y="{base-h:.1f}" width="{bw}" height="{max(h,1.2):.1f}" fill="#E50505"/>'
        bars += f'<text x="{x+bw/2:.1f}" y="{base-h-5:.1f}" text-anchor="middle" font-size="9.5" font-weight="700" font-family="Inter">{l}</text>'
        bars += f'<text x="{x+bw/2:.1f}" y="{base+14}" text-anchor="middle" font-size="9" font-family="Inter" fill="#555">{a}</text>'
    return f'<figure class="chart"><div class="fgt">População 60+ no Brasil, em milhões (1900-2050)</div><svg viewBox="0 0 {W} {Hh}" width="100%"><line x1="0" y1="{base}" x2="{W}" y2="{base}" stroke="#BDBDBD" stroke-width="1"/>{bars}</svg><div class="fonte">Fonte: Instituto Brasileiro de Geografia e Estatística (IBGE).</div></figure>'

# ------------------------------------------------------------------ roadmap 3 anos
def roadmap(tbl):
    rows = [[c.get_text(' ', strip=True) for c in r.find_all(['th', 'td'])] for r in tbl.find_all('tr')]
    head = rows[0][1:]
    out = '<div class="road"><div class="rr rh"><span></span>' + "".join(f'<b class="{"hot" if i==2 else ""}">{h}</b>' for i, h in enumerate(head)) + '</div>'
    for r in rows[1:]:
        out += f'<div class="rr"><b class="rl">{r[0]}</b>' + "".join(f'<div class="rc"><i class="d{i}"></i><span>{T(x)}</span></div>' for i, x in enumerate(r[1:])) + '</div>'
    return out + '</div>'

ICON = {
 'VISÃO': '<svg viewBox="0 0 40 24"><path d="M2 12C8 3 32 3 38 12 32 21 8 21 2 12Z" fill="none" stroke="#E50505" stroke-width="2.4"/><circle cx="20" cy="12" r="5" fill="#E50505"/></svg>',
 'AUDIÇÃO': '<svg viewBox="0 0 40 24"><path d="M13 20c0-5 5-6 5-11a5 5 0 1 0-10 0M18 9a7 7 0 1 1 8 7c-3 1-3 4-3 5" fill="none" stroke="#E50505" stroke-width="2.4" stroke-linecap="round"/></svg>',
 'MOBILIDADE': '<svg viewBox="0 0 40 24"><circle cx="16" cy="4" r="2.6" fill="#E50505"/><path d="M16 8v8l-4 7M16 16l4 7M16 10l-5 4M16 10l6 3 5 9" fill="none" stroke="#E50505" stroke-width="2.4" stroke-linecap="round"/></svg>',
}

# ------------------------------------------------------------------ capítulos
CH = []   # (key, titulo_cabecalho, sumario)
def chapter_html():
    out = []; i0 = next(n for n, it in enumerate(ITEMS) if it[0] == 'el' and it[1].name == 'h1' and txt(it[1]) == 'Introdução')
    n = i0; cur = None; cidx = 0; last_person = None
    def emit(s): out.append(s)
    def open_chapter(key, head):
        nonlocal cur, cidx
        if cur is not None: emit('</section>')
        cidx += 1; cur = f'c{cidx}'
        CH.append((key, head, cur))
        emit(f'<section class="tx {cur}">')
    def nextel(k=1):
        return ITEMS[n + k] if n + k < len(ITEMS) else None
    while n < len(ITEMS):
        it = ITEMS[n]
        if it[0] == 'box':
            _, k, ps = it
            if k == 'fecha':
                if cur is not None: emit('</section>'); cur = None
                q, at = split_attr(" ".join(clean(inner(p)) for p in ps))
                emit(f'<section class="fecho"><img src="img/22_fecho_cidade_acolhe.jpg"><div class="fq"><div class="fil"></div><q>{nb(q)}</q></div><div class="fcap">Imagem ilustrativa gerada por IA</div></section>')
                open_chapter('colofao', 'Expediente')
            else:
                emit(render_box(k, ps))
            n += 1; continue
        if it[0] == 'roadmap':
            emit(roadmap(it[1])); n += 1; continue
        e = it[1]; t = txt(e)
        if e.name == 'p':
            if any(t.startswith(s) for s in SKIP) and not (t.startswith('<gr') and False):
                n += 1; continue
            if t == '' and not e.find('img'):
                n += 1; continue
            # --- gráfico
            if t.startswith('População 60+'):
                emit(grafico()); n += 1
                while n < len(ITEMS) and not (ITEMS[n][0] == 'el' and txt(ITEMS[n][1]).startswith('Fonte:')): n += 1
                n += 1; continue
            # --- três cards (Eixo 1)
            if t == 'Arborização e mortalidade':
                cs = ""
                for k in range(3):
                    a = txt(ITEMS[n + 3 * k][1]); b = ih(ITEMS[n + 3 * k + 1][1])
                    cs += f'<div class="c3"><b>{nb(a)}</b><span>{fixsp(b)}</span></div>'
                emit(f'<div class="c3s">{cs}</div>'); n += 8; continue
            # --- partes
            if t in ('Parte I', 'Parte II'):
                if cur is not None: emit('</section>'); cur = None
                tit = txt(ITEMS[n + 1][1])
                key = 'p1' if t == 'Parte I' else 'p2'
                foto = 'img/21_laboratorio_vivo.jpg' if key == 'p1' else 'img/image16.jpg'
                leg = 'Imagem ilustrativa gerada por IA' if key == 'p1' else 'Participantes do Hub reunidos no workshop de consolidação no Insper.'
                emit(f'<section class="parte">{mk(key)}<div class="pf"><img src="{foto}"><span>{leg}</span></div><div class="pt"><div class="lab">{t}</div><h1>{nb(tit)}</h1><div class="fil"></div></div></section>')
                CH.append((key, None, None))
                n += 2; continue
            # --- imagens
            if e.find('img'):
                nm = img_name(e)
                if nm == 'image1': n += 1; continue
                cap = None
                if nm in ('image3', 'image2', 'image5', 'image12', 'image10', 'image13', 'image14', 'image16'):
                    cap = txt(ITEMS[n + 1][1]); n += 1
                if nm == 'image4':
                    cap = txt(ITEMS[n + 1][1]); n += 2   # legenda + próxima imagem (image7)
                    emit(f'<figure class="ph duo"><div><img src="img/image4.jpg"></div><div><img src="img/image7.jpg"></div><figcaption>{T(cap)}</figcaption></figure>')
                    n += 0; continue
                if nm == 'image7': n += 1; continue
                if nm in ('image6', 'image9', 'image8'):
                    # retrato do palestrante, flutua junto do bloco da pessoa anterior
                    k = last_person
                    if k is not None:
                        out[k] = out[k] + f'<figure class="pfloat"><img src="img/{nm}.jpg"></figure>'
                    n += 1; continue
                if nm == 'image11': n += 1; continue
                emit(f'<figure class="ph{" tall" if nm in ("image14","image9") else ""}"><img src="img/{nm}.jpg"><figcaption>{T(cap) if cap else ""}</figcaption></figure>')
                n += 1; continue
            # --- listas simples do CRI
            if t.startswith('- '):
                lis = []
                while n < len(ITEMS) and ITEMS[n][0] == 'el' and txt(ITEMS[n][1]).startswith('- '):
                    h = clean(inner(ITEMS[n][1])); h = re.sub(r'^-\s+', '', h)
                    lis.append(f'<li>{T(fixsp(h))}</li>'); n += 1
                emit(f'<ul class="lst">{"".join(lis)}</ul>'); continue
            # --- separador
            if t == '*':
                emit('<div class="sep"></div>'); n += 1; continue
            # --- simulador: três caixas
            if t in ('VISÃO', 'AUDIÇÃO', 'MOBILIDADE'):
                cols = ""
                while n < len(ITEMS):
                    tt = txt(ITEMS[n][1]) if ITEMS[n][0] == 'el' else ''
                    if tt.startswith('<BOXE') or tt.startswith('<COMPOR'): n += 1; continue
                    if tt in ('VISÃO', 'AUDIÇÃO', 'MOBILIDADE'):
                        cols += f'<div class="sm">{ICON[tt]}<b>{tt}</b><span>{T(txt(ITEMS[n+1][1]))}</span></div>'; n += 2; continue
                    break
                emit(f'<div class="sims">{cols}</div>'); continue
            # --- subtítulo do eixo (logo após h1 de eixo, tratado no h1)
            emit(P(e)); n += 1; continue
        # ----------------------- títulos
        if e.name == 'h1':
            if t == '':
                n += 1; continue
            m = re.match(r'Eixo (\d) \| (.*)', t)
            if m:
                num, ttl = m.group(1), m.group(2)
                sub = txt(ITEMS[n + 1][1]); perg = ITEMS[n + 2]
                if cur is not None: emit('</section>'); cur = None
                pq = " ".join(clean(inner(p)) for p in perg[2][1:]) if perg[0] == 'box' and len(perg[2]) > 1 else " ".join(clean(inner(p)) for p in perg[2])
                emit(f'<section class="eixo">{mk("e"+num)}<div class="el">Eixo</div><div class="en">{num}</div><h1>{nb(ttl)}</h1><div class="es">{T(sub)}</div><div class="eq"><div class="ql">Pergunta orientadora</div><div class="qt">{T(pq)}</div></div></section>')
                open_chapter('e' + num, f'Eixo {num} | {ttl}')
                n += 3; continue
            key = {'Introdução': 'intro', 'O Hub Cidades & Longevidade': 'hub', 'Imersão no CRI Norte': 'cri',
                   'Abertura': 'abertura', 'Encerramento': 'enc', 'Da agenda à implementação': 'agenda'}.get(t)
            if key is None:
                if t.startswith('Réplicas'): key = 'replicas'
                elif t.startswith('Quatro linhas'): key = 'linhas'
                elif t.startswith('Mesa 1'): key = 'mesa1'
                elif t.startswith('Mesa 2'): key = 'mesa2'
            head = {'mesa1': 'Mesa 1 | O papel do poder público', 'mesa2': 'Mesa 2 | Empresas, organizações sociais e financiadores'}.get(key, t if len(t) < 48 else t.split(':')[0])
            W = ('abertura', 'replicas', 'linhas', 'mesa1', 'mesa2', 'enc', 'agenda')
            cont = key in W and cur is not None and CH and CH[-1][0] in W
            if cont:
                emit(f'<div class="copen w"><h1>{mk(key)}{nb(t)}</h1></div>')
                n += 1; continue
            open_chapter(key, 'Workshop de consolidação' if key in W else head)
            lab = {'abertura': 'Workshop de consolidação', 'replicas': 'Workshop de consolidação', 'linhas': 'Workshop de consolidação',
                   'mesa1': 'Workshop de consolidação', 'mesa2': 'Workshop de consolidação', 'enc': 'Workshop de consolidação',
                   'cri': 'Parte I'}.get(key, '')
            emit(f'<div class="copen">{f"<div class=lab>{lab}</div>" if lab else ""}<h1>{mk(key)}{nb(t)}</h1><div class="fil"></div></div>')
            n += 1; continue
        if e.name == 'h2':
            if t == '': n += 1; continue
            if t == 'Eixo 4 | Economia Urbana e Inteligência de Dados':
                t = 'Eixo 4 | Inovação, Inclusão Digital e Formação'
                conv.LOG.append(('titulo', 'Réplicas, Eixo 4', "título repetia o do Eixo 3; corrigido para o nome do Eixo 4"))
            key = 'como' if t == 'Como o Hub foi construído' else None
            emit(f'<h2>{mk(key) if key else ""}{nb(t)}</h2>'); n += 1; continue
        if e.name == 'h3':
            if e.find('img'):
                nm = img_name(e)
                if nm == 'image11': n += 1; continue
                cap = txt(ITEMS[n + 1][1]); n += 2
                emit(f'<figure class="ph"><img src="img/{nm}.jpg"><figcaption>{T(cap)}</figcaption></figure>'); continue
            if t == '':
                n += 1; continue
            # caixas "Oficinas 1 e 2"
            if t.startswith('Oficinas '):
                sub = ih(ITEMS[n + 1][1]); body = ih(ITEMS[n + 2][1])
                emit(f'<div class="ofi"><h4>{t}</h4><div class="os">{sub}</div><p>{body}</p></div>'); n += 3; continue
            # cards 1..5 do material padronizado
            if re.match(r'\d\. ', t):
                cards = ""
                while n < len(ITEMS) and ITEMS[n][0] == 'el' and ITEMS[n][1].name == 'h3' and re.match(r'\d\. ', txt(ITEMS[n][1])):
                    a = txt(ITEMS[n][1]); d = txt(ITEMS[n + 1][1]); num, ti = a.split('. ', 1)
                    cards += f'<div class="mp"><i>{num}</i><b>{nb(ti)}</b><span>{T(d)}</span></div>'; n += 2
                emit(f'<div class="mps">{cards}</div>'); continue
            nxt = nextel()
            # pessoa (h3 + papel)
            nx = nxt[1] if nxt and nxt[0] == 'el' else None
            if nx is not None and nx.name == 'p' and '.' not in txt(nx) and 0 < len(txt(nx)) < 130 and not txt(nx).startswith('<'):
                emit(f'<div class="pessoa"><h3>{nb(t)}</h3><div class="role">{fixsp(clean(inner(nx)))}</div></div>')
                last_person = len(out) - 1
                n += 2; continue
            emit(f'<h3 class="tema">{nb(t)}</h3>'); n += 1; continue
        if e.name == 'h4':
            n += 1; continue
        emit(P(e)); n += 1
    emit('<p class="ia">As imagens da capa, da abertura da Parte I e da página final são ilustrações geradas por inteligência artificial.</p>')
    if cur is not None: emit('</section>')
    return "".join(out)

# ------------------------------------------------------------------ frente do livro
def participantes():
    i = next(n for n, it in enumerate(ITEMS) if it[0] == 'el' and txt(it[1]).startswith('<p. 4-5'))
    j = next(n for n, it in enumerate(ITEMS) if it[0] == 'el' and txt(it[1]).startswith('[Completar'))
    ps = [ITEMS[k][1] for k in range(i + 1, j)]
    rows = ""
    for a in range(0, len(ps) - 1, 2):
        nome = fixsp(clean(inner(ps[a]))); cargo = fixsp(clean(inner(ps[a + 1])))
        rows += f'<div class="pp"><b>{nome}</b><span>{cargo}</span></div>'
    nota = txt(ITEMS[j][1])
    return rows, nota, len(ps) // 2

def creditos():
    i = next(n for n, it in enumerate(ITEMS) if it[0] == 'el' and txt(it[1]).startswith('<p. 2-3'))
    j = next(n for n, it in enumerate(ITEMS) if it[0] == 'el' and txt(it[1]).startswith('<p. 4-5'))
    ls = [txt(ITEMS[k][1]) for k in range(i + 1, j)]
    grupos = ["Instituição responsável", "Coordenação", "Organização", "Inteligência de dados", "Redação e edição", "Arte, diagramação e revisão"]
    out = ""; g = None; buf = []
    def flush():
        nonlocal out, buf, g
        if g is None: return
        body = ""
        if g in ("Instituição responsável", "Arte, diagramação e revisão"):
            body = "".join(f'<div class="cn">{x}</div>' for x in buf)
        elif g == "Redação e edição":
            body = "".join(f'<div class="cn"><b>{x}</b></div>' for x in buf)
        else:
            for k in range(0, len(buf), 2): body += f'<div class="cn"><b>{buf[k]}</b><span>{buf[k+1]}</span></div>'
        out += f'<div class="cg"><div class="cl">{g}</div>{body}</div>'; buf = []
    for l in ls:
        if l in grupos: flush(); g = l
        else: buf.append(l)
    flush(); return out

SUM = [("Introdução", "intro", 0), ("O Hub Cidades & Longevidade", "hub", 0), ("Como o Hub foi construído", "como", 1),
       ("Parte I | A construção coletiva: quatro eixos de investigação", "p1", 0),
       ("Eixo 1 | Arquitetura, Habitação e Mobilidade", "e1", 1), ("Eixo 2 | Território, Cuidado e Segurança", "e2", 1),
       ("Eixo 3 | Economia Urbana e Inteligência de Dados", "e3", 1), ("Eixo 4 | Inovação, Inclusão Digital e Formação", "e4", 1),
       ("Imersão no CRI Norte", "cri", 0),
       ("Parte II | Workshop de consolidação", "p2", 0), ("Abertura", "abertura", 1),
       ("Réplicas: os eixos sob o olhar dos outros grupos", "replicas", 1),
       ("Quatro linhas de pesquisa para uma cidade que envelhece", "linhas", 1),
       ("Mesa 1 | O papel do poder público", "mesa1", 1),
       ("Mesa 2 | Clima, financiamento, moradia, saneamento e cuidado", "mesa2", 1),
       ("Encerramento", "enc", 1), ("Da agenda à implementação", "agenda", 0)]

def sumario(pg):
    rows = ""
    for t, k, lv in SUM:
        rows += f'<div class="sr l{lv}"><span>{nb(t)}</span><i>{pg.get(k, "")}</i></div>'
    return f'<section class="sum"><h2>Sumário</h2>{rows}</section>'

def capa():
    return f'''<section class="capa"><div class="top"><img src="img/logo_insper.png"></div><div class="rl"></div>
<div class="ph2"><img src="img/01_capa_aerea_sp.jpg"></div>
<div class="ct"><div class="ck">Cidades &amp; Longevidade</div><h1>Hub Cidades &amp; Longevidade</h1><div class="cs">Da construção coletiva à agenda de pesquisa aplicada</div></div>
<div class="ca">Realização: Centro de Estudos das Cidades | Insper</div></section>'''

# ------------------------------------------------------------------ CSS
def css():
    pg_rules = ""
    for k, head, cur in CH:
        if cur:
            h = (head or '').replace('"', "'")
            pg_rules += f'@page {cur}:right{{@top-right{{content:"{h}"}}}}\n.tx.{cur}{{page:{cur}}}\n'
    return open(D / 'base.css', encoding='utf-8').read() + pg_rules

def html(pg, with_mk):
    global MARK
    MARK = with_mk
    CH.clear()
    body = chapter_html()
    rows, nota, npart = participantes()
    front = capa() + f'''<section class="cred front"><img class="lg" src="img/logo_insper.png"><div class="kk">{NOME}</div>{creditos()}</section>
<section class="part front"><h2>Participantes</h2><div class="pg">{rows}</div><div class="pn"><mark>{nota.strip("[]")}</mark></div></section>
{sumario(pg)}'''
    return f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><style>{css()}</style><body>{front}{body}</body></html>'

def render(pg, name, with_mk):
    h = D / f"{name}.html"; h.write_text(html(pg, with_mk), encoding="utf-8")
    subprocess.run(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={D/(name+'.pdf')}", str(h)], check=True, capture_output=True)

def paginas(name):
    doc = fitz.open(D / f"{name}.pdf"); pg = {}
    for i, p in enumerate(doc):
        for m in re.finditer(r'@@(\w+)@@', re.sub(r'\s+', '', p.get_text())):
            pg.setdefault(m.group(1), i + 1)
    return pg, len(doc)

if __name__ == '__main__':
    pg = {}
    for _ in range(3):
        render(pg, "tmp", True); new, n = paginas("tmp")
        if new == pg: break
        pg = new
    render(pg, "Hub_Cidades_Longevidade_classica_v1", False)
    print(pg, n)
