import re, subprocess, json, pathlib, sys
import pyphen, fitz
from conteudo import *

# ===== TEMA (trocar aqui pela identidade do Insper quando chegar o manual) =====
TEMA = dict(INK="#0B2A4A", ACC="#F26B21", PAPER="#F7F4EE", SOFT="#EEF2F6", MUTE="#5B6B7A", LINE="#C9D3DD", MID="#1B4D7A", PALE="#DCE6F0", SKY="#9FB8D0")
FOTOS = {2:("07_destino_proximo.jpg","Destino: a proximidade funcional"),
         3:("10_praca_noite.jpg","A ativação de espaços públicos"),
         4:("12_isolamento_janela.jpg","O isolamento social"),
         6:("14_agente_saude_calor.jpg","Agentes de saúde realizam protocolos de hidratação e proteção térmica"),
         7:("16_cohousing.jpg","Moradias compartilhadas (co-housing)")}
# ==============================================================================
D = pathlib.Path(__file__).parent
hy = pyphen.Pyphen(lang='pt_BR')
SHY = "\u00ad"
def hyph(s):
    parts = re.split(r'(<[^>]+>)', s)
    out=[]
    for p in parts:
        if p.startswith('<'): out.append(p); continue
        out.append(re.sub(r'[A-Za-zÀ-ÿ]{7,}', lambda m: hy.inserted(m.group(0), SHY), p))
    return "".join(out)
def nb(s):  # espaço não separável após palavras de uma letra e antes de %
    s = re.sub(r'(?<![\w<])([aeoAEO]) (?=\S)', '\\1\u00a0', s)
    s = re.sub(r'(\d) (milh|mil)', '\\1\u00a0\\2', s)
    return s
def T(s): return hyph(nb(s))

def ornamento(n):
    import random
    r = random.Random(n*7+3)
    cells=[]; sz=34
    cols=[TEMA["ACC"],TEMA["PAPER"],TEMA["PALE"],TEMA["ACC"],TEMA["MID"]]
    for i in range(4):
        for j in range(5):
            x,y=j*sz,i*sz; c=r.choice(cols); k=r.randint(0,3)
            if k==0: cells.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" fill="{c}"/>')
            elif k==1: cells.append(f'<path d="M{x} {y+sz} A{sz} {sz} 0 0 1 {x+sz} {y} L{x+sz} {y+sz}Z" fill="{c}"/>')
            elif k==2: cells.append(f'<circle cx="{x+sz/2}" cy="{y+sz/2}" r="{sz/2}" fill="{c}"/>')
            else: cells.append(f'<path d="M{x} {y} A{sz} {sz} 0 0 1 {x+sz} {y+sz} L{x} {y+sz}Z" fill="{c}"/>')
    return f'<svg viewBox="0 0 {5*sz} {4*sz}" width="104mm" xmlns="http://www.w3.org/2000/svg">{"".join(cells)}</svg>'

def bloco(b, first):
    t,v = b
    if t=="p":
        return f'<p class="{"first" if first else ""}">{T(v)}</p>'
    if t=="pq": return f'<blockquote class="pq">“{T(v)}”</blockquote>'.replace("““","“").replace("””","”") if not v.startswith("“") else f'<blockquote class="pq">{T(v)}</blockquote>'
    if t=="pilares":
        rows="".join(f'<div class="pl"><b>{a}</b><span>{T(x)}</span></div>' for a,x in v)
        return f'<div class="fig brk"><div class="ft">Os três pilares do diagnóstico</div>{rows}<div class="fonte">Fonte: estrutura do capítulo</div></div>'
    if t=="numeros":
        cells="".join(f'<div class="nm"><b>{a}</b><span>{T(x)}</span></div>' for a,x in v)
        return f'<div class="fig"><div class="ft">Números do capítulo</div><div class="ng">{cells}</div><div class="fonte">Fonte: dados citados no texto; fontes originais a confirmar</div></div>'
    if t=="escala":
        ramp=["#DCE6F0","#9FB8D0","#5E84AB","#2B5983","#0B2A4A"]
        faixas=[(0,40),(40,55),(55,70),(70,85),(85,100)]
        seg="".join(f'<i style="left:{a}%;width:{b-a}%;background:{c}"></i>' for (a,b),c in zip(faixas,ramp))
        ticks="".join(f'<em style="left:{x}%">{x}</em>' for x in (0,40,55,70,85,100))
        leg="".join(f'<div class="lg"><u style="background:{c}"></u><b>{a}</b>{T(x)}</div>' for (a,x),c in zip(ESCALA,ramp))
        return f'<div class="fig"><div class="ft">Índice de Longevidade Territorial: faixas de pontuação, de 0 a 100</div><div class="bar">{seg}</div><div class="tk">{ticks}</div>{leg}<div class="fonte">Fonte: capítulo 5 do texto</div></div>'
    if t=="dims":
        rows="".join(f'<div class="dr"><div class="dl">{n}</div><div class="db"><i style="width:{v*4.5}%"></i><b>{v}%</b></div></div>' for n,v in DIMS)
        return f'<div class="fig"><div class="ft">Peso de cada dimensão no índice, em %</div>{rows}<div class="fonte">Fonte: capítulo 5 do texto</div></div>'

FILL=set()
def orn_html(s):
    n=s["n"]
    if n in FOTOS:
        f,leg=FOTOS[n]
        return f'<section class="orn foto s{n}"><img src="img/{f}"><div class="cap"><b>{nb(leg)}</b><span>Imagem ilustrativa gerada por IA</span></div><div class="mini">{ornamento(n)}</div></section>'
    return f'<section class="orn s{n}">{ornamento(n)}</section>'
def secao(s):
    main, _, sub = s["titulo"].partition(": ")
    sub = sub[:1].upper()+sub[1:] if sub else ""
    corpo=[]; first=True
    for b in s["blocos"]:
        corpo.append(bloco(b, first and b[0]=="p"))
        if b[0]=="p": first=False
    nota = '<section class="notas"><div class="lab2">Notas</div>'+'<div class="pt"></div>'*17+'</section>' if s["n"] in FILL else ''
    return f'''{nota}
{orn_html(s)}
<section class="ab s{s["n"]}"><div class="lab">Seção {s["n"]}</div><div class="n">{s["n"]:02d}</div>
<h1>{nb(main)}</h1><div class="sub">{nb(sub)}</div><div class="fil"></div><p class="lede">{nb(s["lede"])}</p></section>
<section class="tx s{s["n"]}">{"".join(corpo)}</section>'''

def anexo():
    it="".join(f'<div class="it"><div class="d">{d}</div><div class="dot"></div><div class="t"><b>{T(a)}</b>{T(b)}</div></div>' for d,a,b in TIMELINE)
    rm="".join(f'<div><b>{i+1}</b><strong>{a}</strong>{T(b)}</div>' for i,(a,b) in enumerate(ROADMAP))
    return f'''<section class="tx anexo"><div class="lab2">Anexo</div><h2>Linha do tempo e próximos passos</h2>
<div class="tl">{it}</div><div class="fonte">Fonte: atas das reuniões do CEP Lab e Insper</div>
<div class="ft2">Roadmap</div><div class="rm">{rm}</div><div class="fonte">Fonte: estrutura do texto</div></section>'''

def css(pages):
    pn = "".join(f'@page s{s["n"]}:right{{@top-right{{content:"{s["curto"]}"}}}}\n' for s in S)
    pn += '@page anexo:right{@top-right{content:"Linha do tempo"}}\n'
    return TEMAIZE('''
@page{size:148mm 210mm;margin:19mm 16mm 22mm 20mm}
@page:left{margin:19mm 20mm 22mm 16mm;@top-left{content:"Cidades da Longevidade";font:600 6.5pt Inter;letter-spacing:.16em;text-transform:uppercase;color:#5B6B7A;vertical-align:bottom;padding-bottom:5mm}
 @bottom-left{content:counter(page);font:700 8pt Inter;color:#F26B21;vertical-align:top;padding-top:6mm}}
@page:right{@top-right{font:600 6.5pt Inter;letter-spacing:.16em;text-transform:uppercase;color:#5B6B7A;vertical-align:bottom;padding-bottom:5mm}
 @bottom-right{content:counter(page);font:700 8pt Inter;color:#F26B21;vertical-align:top;padding-top:6mm}}
'''+pn+'''
@page front:left{@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page front:right{@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page ab:left{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page ab:right{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page orn:left{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
@page orn:right{margin:0;@top-left{content:none}@top-right{content:none}@bottom-left{content:none}@bottom-right{content:none}}
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Liberation Serif',serif;color:#0B2A4A;font-size:10.3pt;line-height:1.45}
section{break-after:auto}
.front{page:front;height:160mm;break-after:page;position:relative}
.orn{page:orn;break-before:page;height:209.2mm;background:#0B2A4A;display:flex;align-items:center;justify-content:center}
.orn.foto{display:block;position:relative}
.orn.foto img{display:block;width:148mm;height:98.7mm;object-fit:cover}
.orn.foto .cap{padding:6mm 14mm 0 22mm;color:#F7F4EE;font:400 7pt Inter}
.orn.foto .cap b{display:block;font:700 10pt/1.3 'Inter Display';margin-bottom:1.5mm}
.orn.foto .cap span{color:#9FB8D0;font-size:6.5pt;letter-spacing:.04em}
.orn.foto .mini{position:absolute;bottom:14mm;right:14mm;width:44mm}
.orn.foto .mini svg{width:44mm;height:auto}
.ab{page:ab;break-before:page;break-after:page;height:209.2mm;background:#0B2A4A;color:#F7F4EE;padding:24mm 18mm 18mm 22mm;position:relative;overflow:hidden}
.ab .lab{font:700 7.5pt Inter;letter-spacing:.22em;text-transform:uppercase;color:#F26B21}
.ab .n{font:900 118pt/1 'Inter Display';color:#F26B21;margin-top:20mm;letter-spacing:-.03em}
.ab h1{font:800 22pt/1.08 'Inter Display';text-transform:uppercase;margin-top:7mm;letter-spacing:-.01em}
.ab .sub{font:600 11pt/1.3 Inter;color:#9FB8D0;margin-top:3mm}
.ab .fil{width:22mm;height:1.6mm;background:#F26B21;margin:8mm 0}
.ab .lede{font-size:13pt;line-height:1.45;max-width:100mm;color:#E8E4DA;font-style:italic}
.tx{text-align:justify}
.tx.s1,.tx.s2,.tx.s3,.tx.s4,.tx.s5,.tx.s6,.tx.s7,.tx.s8,.tx.anexo{break-before:page}
.tx p{margin-bottom:2.6mm;orphans:3;widows:3}
.tx p.first::first-letter{float:left;font:900 38pt/.82 'Inter Display';color:#F26B21;padding:1.2mm 2mm 0 0}
.pq{border-left:1.4mm solid #F26B21;padding:1mm 0 1mm 5mm;margin:4mm 0;font:700 13pt/1.25 'Inter Display';text-align:left;break-inside:avoid}
.fig.brk{break-inside:avoid}.pl{break-inside:avoid}
.fig{background:#EEF2F6;border-top:1.2mm solid #F26B21;padding:3.4mm 4.5mm;margin:4mm 0;break-inside:avoid;text-align:left;font-family:Inter}
.ft{font:800 8.2pt/1.25 Inter;margin-bottom:3mm}
.fonte{font:400 6.5pt Inter;color:#5B6B7A;margin-top:3mm}
.pl{display:flex;gap:3mm;padding:1.3mm 0;border-bottom:.25mm solid #C9D3DD}
.pl:last-of-type{border-bottom:none}
.pl b{font:800 11pt 'Inter Display';width:21mm;flex:none;color:#F26B21}
.pl span{font:400 8.1pt/1.33 Inter}
.ng{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.nm b{display:block;font:900 24pt/1 'Inter Display';color:#F26B21}
.nm span{font:400 8pt/1.3 Inter;display:block;margin-top:1mm}
.bar{position:relative;height:9mm;margin-top:1mm}
.bar i{position:absolute;top:0;bottom:0}
.tk{position:relative;height:5mm;margin-bottom:3mm}
.tk em{position:absolute;font:700 6.5pt Inter;transform:translateX(-50%);font-style:normal;top:1mm}
.lg{display:flex;align-items:center;font:400 8.2pt Inter;margin-bottom:1.6mm}
.lg u{width:3.5mm;height:3.5mm;margin-right:2.5mm;flex:none}
.lg b{width:17mm;font-weight:800}
.dr{margin-bottom:2.2mm}
.dl{font:400 8pt Inter;margin-bottom:.6mm}
.db{position:relative;height:4.4mm;background:transparent}
.db i{display:block;height:100%;background:#0B2A4A}
.db b{position:absolute;top:.5mm;font:800 7.5pt Inter;margin-left:1.5mm;color:#F7F4EE}
.db i+b{left:0}
.lab2{font:700 7.5pt Inter;letter-spacing:.22em;text-transform:uppercase;color:#F26B21}
.anexo h2{font:800 17pt/1.1 'Inter Display';margin:2mm 0 6mm;text-align:left}
.tl .it{display:flex;margin-bottom:3.8mm;position:relative}
.tl .it:before{content:'';position:absolute;left:18.4mm;top:2mm;bottom:-6mm;width:.4mm;background:#0B2A4A;opacity:.25}
.tl .it:last-child:before{display:none}
.tl .d{width:15mm;font:800 10pt 'Inter Display';color:#F26B21}
.tl .dot{width:3.4mm;height:3.4mm;border-radius:50%;background:#F26B21;margin:.6mm 4mm 0 0;flex:none;z-index:1}
.tl .t{font:400 8.2pt/1.3 Inter;text-align:left}.tl .t b{display:block;font-size:9pt}
.ft2{font:700 7.5pt Inter;letter-spacing:.2em;text-transform:uppercase;color:#5B6B7A;margin:6mm 0 2mm}
.rm{display:flex;gap:1.5mm}
.rm div{flex:1;background:#0B2A4A;color:#F7F4EE;padding:4mm 3mm;font:400 7.2pt/1.25 Inter;text-align:left;clip-path:polygon(0 0,90% 0,100% 50%,90% 100%,0 100%)}
.rm b{display:block;font:900 14pt 'Inter Display';color:#F26B21}
.rm strong{display:block;font-size:7.8pt;margin-bottom:1mm}
/* front */
.rosto{page:front;break-after:page;height:150mm;display:flex;flex-direction:column}
.rosto .k{font:700 7.5pt Inter;letter-spacing:.22em;text-transform:uppercase;color:#F26B21;margin-top:24mm}
.rosto h1{font:900 38pt/1 'Inter Display';text-transform:uppercase;margin-top:10mm;letter-spacing:-.02em}
.rosto .st{font:600 12pt/1.3 Inter;color:#5B6B7A;margin-top:6mm;max-width:90mm}
.rosto .fil{width:22mm;height:1.6mm;background:#F26B21;margin:10mm 0}
.rosto .au{margin-top:auto;font:800 11pt Inter}
.rosto .vs{margin-top:2mm;font:400 7pt Inter;color:#5B6B7A}
.notas{page:front;break-before:page;height:160mm}
.notas .pt{height:8.5mm;border-bottom:.35mm dotted #9FB8D0}
.notas .lab2{margin-bottom:4mm}
.sum{page:front;break-after:page;height:160mm}
.sum h2{font:800 17pt 'Inter Display';margin-bottom:8mm}
.sum .row{display:flex;align-items:baseline;margin-bottom:4mm;font:400 9.6pt/1.3 Inter}
.sum .row b{font:900 13pt 'Inter Display';color:#F26B21;width:11mm;flex:none}
.sum .row span{flex:1}
.sum .row i{font-style:normal;font-weight:800;margin-left:3mm}
.epi{page:front;break-after:page;height:160mm;display:flex;flex-direction:column;justify-content:center}
.epi q{font:italic 17pt/1.35 'Liberation Serif',serif;quotes:"“" "”"}
.epi .fil{width:22mm;height:1.6mm;background:#F26B21;margin-bottom:8mm}
''')
def TEMAIZE(c):
    for k,v in TEMA.items():
        c=c.replace(v,"@@"+k+"@@") if False else c
    m={"#0B2A4A":"INK","#F26B21":"ACC","#F7F4EE":"PAPER","#EEF2F6":"SOFT","#5B6B7A":"MUTE","#C9D3DD":"LINE","#1B4D7A":"MID","#DCE6F0":"PALE","#9FB8D0":"SKY"}
    for hexa,k in m.items(): c=c.replace(hexa,TEMA[k])
    return c
def html(pg):
    sum_rows="".join(f'<div class="row"><b>{s["n"]:02d}</b><span>{nb(s["titulo"])}</span><i>{pg.get(str(s["n"]),"")}</i></div>' for s in S)
    sum_rows+=f'<div class="row"><b>+</b><span>Anexo: linha do tempo e próximos passos</span><i>{pg.get("anexo","")}</i></div>'
    front=f'''<section class="rosto"><div class="k">Insper Longevidade | CEP Lab</div><h1>{TITULO}</h1><div class="fil"></div><div class="st">{SUBTITULO}</div><div class="au">Will</div><div class="vs">Versão clássica | primeira versão para revisão</div></section>
<section class="sum"><h2>Sumário</h2>{sum_rows}</section>
<section class="epi"><div class="fil"></div><q>{EPIGRAFE}</q></section>'''
    return f'<!doctype html><html lang="pt-BR"><meta charset="utf-8"><style>{css(pg)}</style><body>{front}{"".join(secao(s) for s in S)}{anexo()}</body></html>'

def render(pg, name):
    h=D/f"{name}.html"; h.write_text(html(pg),encoding="utf-8")
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--no-pdf-header-footer",f"--print-to-pdf={D/(name+'.pdf')}",str(h)],check=True,capture_output=True)
def paginas(name):
    doc=fitz.open(D/f"{name}.pdf"); pg={}
    for i,p in enumerate(doc):
        t=p.get_text().lower()
        m=re.search(r's\s*e\s*ç\s*ã\s*o\s+(\d)',t)
        if m and len(t.split())<90 and str(m.group(1)) not in pg: pg[m.group(1)]=i+1
        if 'linha do tempo e próximos passos' in t and 'anexo' in t and len(t.split())>40 and 'sumário' not in t: pg['anexo']=i+1
    return pg, len(doc)
pg={}
for _ in range(16):
    render(pg,"tmp"); new,n=paginas("tmp")
    bad=[k for k in sorted(new) if k!='anexo' and new[k]%2==0 and int(k) not in FILL]
    if bad:
        FILL.add(int(bad[0])); continue
    if new==pg: break
    pg=new
render(pg,"Cidades_da_Longevidade_classica_v2")
print(pg,n)
