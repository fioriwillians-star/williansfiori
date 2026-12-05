"""Lê o HTML diagramado do e-book e gera blocos estruturados (JSON) para Word e PowerPoint."""
import json, re, sys
from bs4 import BeautifulSoup, NavigableString
from PIL import Image
import build, conv
SHY = "­"
html = build.html({}, False)
soup = BeautifulSoup(html, 'lxml')
body = soup.body

def clean(s): return s.replace(SHY, '').replace(' ', ' ')
def runs(el):
    out = []
    def walk(n, st):
        for c in n.children:
            if isinstance(c, NavigableString):
                t = clean(str(c))
                if t: out.append(dict(t=t, **st))
            elif c.name in ('strong', 'b'):
                s2 = dict(st, b=True)
                if 'nm' in (c.get('class') or []): s2['nm'] = True
                walk(c, s2)
            elif c.name in ('em', 'i') and 'mk' not in (c.get('class') or []): walk(c, dict(st, i=True))
            elif c.name == 'mark': walk(c, dict(st, mk=True))
            elif c.name == 'br': out.append(dict(t='\n', **st))
            else: walk(c, st)
    walk(el, {})
    # junta runs vizinhos iguais
    m = []
    for r in out:
        if m and {k: v for k, v in m[-1].items() if k != 't'} == {k: v for k, v in r.items() if k != 't'}: m[-1]['t'] += r['t']
        else: m.append(r)
    return m
def txt(el): return clean(el.get_text(' ', strip=True))
def img(src):
    p = 'img/' + src.split('/')[-1]
    w, h = Image.open(p).size
    return dict(src=p, w=w, h=h)

def tx_children(sec):
    bl = []
    for c in sec.children:
        if not getattr(c, 'name', None): continue
        cl = c.get('class') or []
        if c.name == 'div' and 'copen' in cl:
            lab = c.find('div', class_='lab')
            bl.append(dict(t='chapter', label=txt(lab) if lab else '', title=txt(c.find('h1')).replace('@@', '')))
            continue
        if c.name == 'h2': bl.append(dict(t='h2', text=txt(c))); continue
        if c.name == 'h3': bl.append(dict(t='h3', text=txt(c))); continue
        if c.name == 'p':
            bl.append(dict(t='note' if 'ia' in cl else 'p', r=runs(c))); continue
        if c.name == 'div' and 'pessoa' in cl:
            bl.append(dict(t='pessoa', name=txt(c.find('h3')), role=txt(c.find('div', class_='role')))); continue
        if c.name == 'figure' and 'pfloat' in cl:
            bl.append(dict(t='portrait', **img(c.find('img')['src']))); continue
        if c.name == 'figure' and 'chart' in cl:
            bl.append(dict(t='chart')); continue
        if c.name == 'figure' and 'ph' in cl:
            im = [img(i['src']) for i in c.find_all('img')]
            fc = c.find('figcaption')
            bl.append(dict(t='figure', imgs=im, cap=txt(fc) if fc else '')); continue
        if c.name == 'ul': bl.append(dict(t='ul', items=[runs(li) for li in c.find_all('li')])); continue
        if c.name == 'div' and 'sep' in cl: continue
        if c.name == 'aside':
            if 'quote' in cl:
                at = c.find('div', class_='at')
                bl.append(dict(t='quote', r=runs(c.find('div', class_='qt')), at=txt(at) if at else '', fim='fim' in cl))
            elif 'perg' in cl:
                pl = c.find('div', class_='pl')
                bl.append(dict(t='perg', label=txt(pl) if pl else '', r=runs(c.find('div', class_='pt'))))
            elif 'cards' in cl:
                bt = c.find('div', class_='bt'); items = []
                for cr in c.find_all('div', class_='cr'):
                    n = txt(cr.find('i')); d = cr.find_all('div', recursive=False)[0]
                    b = d.find('b')
                    if b: items.append(dict(n=n, title=runs(b), body=[runs(p) for p in d.find_all('p')]))
                    else: items.append(dict(n=n, title=runs(d), body=[]))
                cf = c.find('div', class_='cf')
                bl.append(dict(t='cards', title=txt(bt) if bt else '', items=items, foot=txt(cf) if cf else ''))
            elif 'chk' in cl:
                bt = c.find('div', class_='bt')
                bl.append(dict(t='chk', kind='icones' if 'icones' in cl else 'checks', title=txt(bt) if bt else '', items=[runs(li) for li in c.find_all('li')]))
            elif 'nums' in cl:
                bt = c.find('div', class_='bt')
                bl.append(dict(t='nums', title=txt(bt) if bt else '', items=[dict(b=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='bn')]))
            elif 'flux' in cl:
                bt = c.find('div', class_='bt')
                bl.append(dict(t='flux', title=txt(bt) if bt else '', steps=[txt(x) for x in c.find_all('div', class_='fl')]))
            elif 'tline' in cl:
                bt = c.find('div', class_='bt')
                bl.append(dict(t='tline', title=txt(bt) if bt else '', rows=[dict(d=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='tr')]))
            elif 'cdd' in cl:
                bl.append(dict(t='cdd', items=[dict(b=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='cd')]))
            elif 'meta' in cl:
                bl.append(dict(t='meta', r=runs(c)))
            continue
        if c.name == 'div' and 'c3s' in cl:
            bl.append(dict(t='c3', items=[dict(b=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='c3')])); continue
        if c.name == 'div' and 'ofi' in cl:
            bl.append(dict(t='ofi', title=txt(c.find('h4')), sub=txt(c.find('div', class_='os')), r=runs(c.find('p')))); continue
        if c.name == 'div' and 'mps' in cl:
            bl.append(dict(t='mps', items=[dict(n=txt(x.find('i')), b=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='mp')])); continue
        if c.name == 'div' and 'sims' in cl:
            bl.append(dict(t='sims', items=[dict(b=txt(x.find('b')), s=txt(x.find('span'))) for x in c.find_all('div', class_='sm')])); continue
        if c.name == 'div' and 'road' in cl:
            rows = []
            for r in c.find_all('div', class_='rr'):
                if 'rh' in (r.get('class') or []): head = [txt(b) for b in r.find_all('b')]
                else: rows.append(dict(l=txt(r.find('b', class_='rl')), c=[txt(x.find('span')) for x in r.find_all('div', class_='rc')]))
            bl.append(dict(t='road', head=head, rows=rows)); continue
    return bl

doc = dict(credits=[], participants=[], sections=[])
for sec in body.children:
    if not getattr(sec, 'name', None) or sec.name != 'section': continue
    cl = sec.get('class') or []
    if 'cred' in cl:
        for g in sec.find_all('div', class_='cg'):
            doc['credits'].append(dict(label=txt(g.find('div', class_='cl')), items=[
                dict(b=txt(x.find('b')) if x.find('b') else '', s=txt(x.find('span')) if x.find('span') else (txt(x) if not x.find('b') else '')) for x in g.find_all('div', class_='cn')]))
    elif 'part' in cl:
        for p in sec.find_all('div', class_='pp'):
            doc['participants'].append(dict(n=txt(p.find('b')), r=txt(p.find('span')), mk=bool(p.find('mark'))))
        doc['participants_note'] = txt(sec.find('div', class_='pn'))
    elif 'parte' in cl:
        doc['sections'].append(dict(t='parte', label=txt(sec.find('div', class_='lab')), title=txt(sec.find('h1')),
                                    img=img(sec.find('img')['src']), cap=txt(sec.find('span'))))
    elif 'eixo' in cl:
        doc['sections'].append(dict(t='eixo', num=txt(sec.find('div', class_='en')), title=txt(sec.find('h1')),
                                    sub=txt(sec.find('div', class_='es')), perg=txt(sec.find('div', class_='qt'))))
    elif 'fecho' in cl:
        doc['sections'].append(dict(t='fecho', img=img(sec.find('img')['src']), text=txt(sec.find('q'))))
    elif 'tx' in cl:
        doc['sections'] += tx_children(sec)
json.dump(doc, open('doc.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(b['t'] for b in doc['sections']), len(doc['participants']), len(doc['credits']))
