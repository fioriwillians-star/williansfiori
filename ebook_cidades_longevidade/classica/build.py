import re, subprocess, json, pathlib, sys
import pyphen, fitz
from conteudo import *

# ===== TEMA (trocar aqui pela identidade do Insper quando chegar o manual) =====
TEMA = dict(INK="#000000", ACC="#E50505", PAPER="#FFFFFF", SOFT="#FFFFFF", MUTE="#555555", LINE="#E2E2E2", MID="#7F1582", PALE="#E2E2E2", SKY="#BDBDBD")
CORES = dict(teal="#019881", laranja="#FF4B01", ambar="#FFA701", roxo="#7F1582", fundo="#F4F4F4")
FOTOS = {1:(["03_conjuntos_massa.jpg"],"Produção de unidades em massa"),
         2:(["08a_rua_arborizada.jpg","08b_rua_sem_arvores.jpg"],"O CEP é mais importante que o DNA"),
         3:(["09_urbanismo_social_encosta.jpg"],"A matriz de Medellín"),
         4:(["12_isolamento_janela.jpg"],"O isolamento social"),
         6:(["13_ilha_de_calor.jpg"],"Ilhas de calor"),
         5:(["02_capa_visual_rua.jpg"],"O Observatório de Saúde Urbana"),
         7:(["16_cohousing.jpg"],"Moradias compartilhadas (co-housing)"),
         8:(["21_laboratorio_vivo.jpg"],"Laboratório Vivo")}
CAPA="01_capa_aerea_sp.jpg"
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
    cols=[TEMA["ACC"],TEMA["ACC"],"#FFFFFF","#E2E2E2",CORES["laranja"],CORES["ambar"],CORES["teal"]]
    for i in range(4):
        for j in range(5):
            x,y=j*sz,i*sz; c=r.choice(cols); k=r.randint(0,3)
            if k==0: cells.append(f'<rect x="{x}" y="{y}" width="{sz}" height="{sz}" fill="{c}"/>')
            elif k==1: cells.append(f'<path d="M{x} {y+sz} A{sz} {sz} 0 0 1 {x+sz} {y} L{x+sz} {y+sz}Z" fill="{c}"/>')
            elif k==2: cells.append(f'<circle cx="{x+sz/2}" cy="{y+sz/2}" r="{sz/2}" fill="{c}"/>')
            else: cells.append(f'<path d="M{x} {y} A{sz} {sz} 0 0 1 {x+sz} {y+sz} L{x} {y+sz}Z" fill="{c}"/>')
    return f'<svg viewBox="0 0 {5*sz} {4*sz}" width="104mm" xmlns="http://www.w3.org/2000/svg">{"".join(cells)}</svg>'

def bloco(b, first):
    t,v = b[0],(b[1:] if b[0] in ('foto','fecho') else b[1])
    if t=="p":
        return f'<p class="{"first" if first else ""}">{T(v)}</p>'
    if t=="pq": return f'<blockquote class="pq">“{T(v)}”</blockquote>'.replace("““","“").replace("””","”") if not v.startswith("“") else f'<blockquote class="pq">{T(v)}</blockquote>'
    if t=="foto":
        return f'<figure class="ph"><img src="img/{v[0]}"><figcaption><b>{nb(v[1])}</b><span>Imagem ilustrativa gerada por IA</span></figcaption></figure>'
    if t=="triptico":
        tp="".join(f'<div class="tp"><img src="img/{f}"><i>{l}</i></div>' for f,l in v)
        return f'</section><section class="trip">{tp}<div class="tpc">Imagens ilustrativas geradas por IA</div></section><section class="tx cont s@@N@@">'
    if t=="fecho":
        return f'</section><section class="fecho"><img src="img/{v[0]}"><div class="fq"><div class="fil"></div><q>{nb(v[1])}</q></div></section><section class="tx cont s@@N@@">'
    if t=="pilares":
        rows="".join(f'<div class="pl"><b>{a}</b><span>{T(x)}</span></div>' for a,x in v)
        return f'<div class="fig brk"><div class="ft">Os três pilares do diagnóstico</div>{rows}<div class="fonte">Fonte: estrutura do capítulo</div></div>'
    if t=="numeros":
        cells="".join(f'<div class="nm"><b>{a}</b><span>{T(x)}</span></div>' for a,x in v)
        return f'<div class="fig"><div class="ft">Números do capítulo</div><div class="ng">{cells}</div><div class="fonte">Fonte: dados citados no texto; fontes originais a confirmar</div></div>'
    if t=="escala":
        ramp=["#E50505","#FF4B01","#FFA701","#6FC3B4","#019881"]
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
        fs,leg=FOTOS[n]
        h = 90 if len(fs)==2 else 98.7
        imgs="".join(f'<img src="img/{f}" style="height:{h}mm">' for f in fs)
        mini = ""
        return f'<section class="orn foto s{n}">{imgs}<div class="cap"><b>{nb(leg)}</b><span>Imagem ilustrativa gerada por IA</span></div>{mini}</section>'
    return ''
def destaque(n):
    def pqs(sec):
        return [b[1] for b in sec["blocos"] if b[0]=="pq"]
    i=n-1; q=None
    if i>=1 and pqs(S[i-1]): q=pqs(S[i-1])[-1]
    elif pqs(S[i]): q=pqs(S[i])[0]
    else: q=S[i]["lede"]
    return f'<section class="dest"><div class="rb"></div><q>{nb(q)}</q><div class="ds">Cidades da Longevidade</div></section>'

def secao(s):
    main, _, sub = s["titulo"].partition(": ")
    sub = sub[:1].upper()+sub[1:] if sub else ""
    corpo=[]; first=True
    blocos=list(s["blocos"])
    if s["n"]==8:
        blocos.insert(len(blocos)-1,("pq","A longevidade não é um nicho demográfico; é o futuro inescapável da governança urbana e do mercado."))
    for b in blocos:
        corpo.append(bloco(b, first and b[0]=="p"))
        if b[0]=="p": first=False
    nota = destaque(s["n"]) if s["n"] in FILL else ''
    return f'''{nota}
{orn_html(s)}
<section class="ab s{s["n"]}"><div class="lab">Seção {s["n"]}</div><div class="n">{s["n"]:02d}</div>
<h1>{nb(main)}</h1><div class="sub">{nb(sub)}</div><div class="fil"></div><p class="lede">{nb(s["lede"])}</p></section>
<section class="tx s{s["n"]}">{"".join(corpo).replace("@@N@@",str(s["n"]))}</section>'''

def anexo():
    blocos=[("Jun a set","Conceito e articulação","Modelagem do Hub e oficinas online de construção coletiva","#fff","#000"),
            ("16/09","Workshop","Encontro presencial no Insper que propõe os quatro produtos","#000","#fff"),
            ("Out e nov","Refinamento com especialistas","13 encontros em oito semanas, com a plataforma, os grupos dos 4 produtos e a SES-SP","#019881","#fff"),
            ("01/12","Jornada","Especialistas e gestores refinam as propostas, produto a produto","#FF4B01","#fff")]
    tl="".join(f'<div class="tb" style="background:{bg};color:{fg}"><b>{d}</b><div><strong>{t}</strong>{T(x)}</div></div>' for d,t,x,bg,fg in blocos)
    nums="".join(f'<div class="n3"><i style="background:{c}"></i><b>{n}</b><span>{x}</span></div>' for n,x,c in [("13","encontros de refinamento, em out e nov","#019881"),("26","semanas de construção, de junho a hoje","#FFA701"),("4","grupos, um por produto","#FF4B01")])
    a1=f'''<section class="tx anexo a1"><div class="lab2">Anexo | Como chegamos até aqui</div><h2>Do workshop à Jornada</h2>{tl}
<div class="n3g">{nums}</div>
<div class="call"><b>Workshop de 16/09/2026, no Insper:</b> 66 profissionais de mais de 30 instituições propuseram os quatro produtos do Hub.</div>
<div class="fonte">Fonte: apresentação da Jornada de 01/12/2026, Hub Cidades &amp; Longevidade (registros de reunião, jun a nov/2026).</div></section>'''
    fases=[("1","Mapear","#019881","#fff","Quem perde função, onde e por quê?","Dados e score por território","Mapa do problema"),
           ("2","Desenhar","#FFA701","#000","Qual solução, e quem a viabiliza?","Oficinas: do problema ao resultado esperado","Ficha da solução"),
           ("3","Testar","#FF4B01","#fff","Funciona em pequena escala?","Piloto-modelo e roadmap","Piloto de 6 meses"),
           ("4","Medir","#7F1582","#fff","Entregou o que prometeu?","Indicadores de alcance, efeito e adoção (RE-AIM)","Painel de resultados"),
           ("5","Escalar","#E50505","#fff","Vale expandir e manter?","Governança em rede e parcerias","Decisão e financiamento")]
    fr="".join(f'<div class="fs"><div class="fh" style="background:{c};color:{fg}"><b>{n}</b>{nm}</div><div class="fb"><div class="fq"><small>Pergunta</small>{q}</div><div><small>Como fazemos</small>{co}</div><div><small>Entrega</small>{en}</div></div></div>' for n,nm,c,fg,q,co,en in fases)
    st='<div class="stg"><div style="background:#000;color:#fff"><b>Feito</b>Discovery e workshop mapearam os problemas e desenharam as propostas</div><div style="background:#FF4B01;color:#fff"><b>Agora</b>Refino dos 4 produtos até um piloto de 6 meses</div><div style="background:#fff;color:#000"><b>2027 e 2028</b>Medir resultados e escalar o que funciona</div></div>'
    a2=f'''<section class="tx anexo a2"><div class="lab2">Anexo | Ciência de implementação, método do Hub</div><h2>Cinco fases, da ideia à escala</h2>{fr}{st}
<div class="fonte">Fonte: Hub Cidades &amp; Longevidade, modelo de projeto (2026); roadmap 2026 a 2028.</div></section>'''
    prods=[("A","Observatório","#7F1582","#fff","Decide-se sem dado por território, idade e vulnerabilidade."),
           ("C","Moradias","#FF4B01","#fff","A casa e o bairro não acompanham a perda de capacidade."),
           ("B","Agenda cultural","#FFA701","#000","Pouca convivência entre gerações e etarismo."),
           ("D","Acessibilidade digital","#019881","#fff","Serviços de saúde e digitais que a pessoa idosa não consegue usar.")]
    pr="".join(f'<div class="pd"><div class="pn" style="background:{c};color:{fg}"><b>{l}</b>{nm}</div><div class="pc"><small>Causa-raiz proposta</small>{x}</div></div>' for l,nm,c,fg,x in prods)
    a3=f'''<section class="tx anexo a3"><div class="lab2">Anexo | Como chegamos a quatro produtos</div><h2>De 13 projetos a 4 produtos, pela causa-raiz</h2>{pr}
<div class="call"><b>Próximo passo:</b> produtos consolidados, para a devolutiva de 14/12.</div>
<div class="fonte">Fonte: consolidação dos eixos do Hub (2026). Causas-raiz: leitura do Hub, a validar.</div>
<div class="colo">As imagens deste material são ilustrações geradas por inteligência artificial e não registram pessoas, lugares ou eventos reais.</div></section>'''
    return a1+a2+a3
def css(pages):
    pn = "".join(f'@page s{s["n"]}:right{{@top-right{{content:"{s["curto"]}"}}}}\n' for s in S)
    pn += '@page anexo:right{@top-right{content:"Anexo"}}\n'
    return TEMAIZE('''
@font-face{font-family:Poppins;font-weight:400;src:url(fonts/poppins-latin-400-normal.woff2)}
@font-face{font-family:Poppins;font-weight:600;src:url(fonts/poppins-latin-600-normal.woff2)}
@font-face{font-family:Poppins;font-weight:700;src:url(fonts/poppins-latin-700-normal.woff2)}
@font-face{font-family:Poppins;font-weight:800;src:url(fonts/poppins-latin-800-normal.woff2)}
@font-face{font-family:Poppins;font-weight:900;src:url(fonts/poppins-latin-900-normal.woff2)}
@font-face{font-family:Gelasio;font-weight:400;font-style:normal;src:url(fonts/gelasio-latin-400-normal.woff2)}
@font-face{font-family:Gelasio;font-weight:400;font-style:italic;src:url(fonts/gelasio-latin-400-italic.woff2)}
@font-face{font-family:Gelasio;font-weight:700;font-style:normal;src:url(fonts/gelasio-latin-700-normal.woff2)}
@font-face{font-family:Gelasio;font-weight:700;font-style:italic;src:url(fonts/gelasio-latin-700-italic.woff2)}
@font-face{font-family:Inter;font-weight:400;src:url(fonts/inter-latin-400-normal.woff2)}
@font-face{font-family:Inter;font-weight:600;src:url(fonts/inter-latin-600-normal.woff2)}
@font-face{font-family:Inter;font-weight:700;src:url(fonts/inter-latin-700-normal.woff2)}
@font-face{font-family:Inter;font-weight:800;src:url(fonts/inter-latin-800-normal.woff2)}
html{background:#F4F4F4}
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
body{font-family:Gelasio,serif;color:#0B2A4A;font-size:10.3pt;line-height:1.45}
section{break-after:auto}
.orn,.ab,.fecho,.trip,.capa{contain:paint}
.front{page:front;height:160mm;break-after:page;position:relative}
.orn{page:orn;break-before:page;height:209.2mm;background:#0B2A4A;display:flex;align-items:center;justify-content:center}

.tx.s1,.tx.s2,.tx.s3,.tx.s4,.tx.s5,.tx.s6,.tx.s7,.tx.s8{page:auto}
.tx.s1{page:s1}
.tx.s2{page:s2}
.tx.s3{page:s3}
.tx.s4{page:s4}
.tx.s5{page:s5}
.tx.s6{page:s6}
.tx.s7{page:s7}
.tx.s8{page:s8}

.tx.cont{break-before:page}
.tx{break-after:page}
.tx:empty{display:none}
.ph{margin:4.5mm 0;break-inside:avoid;text-align:left}
.ph img{display:block;width:100%;height:54mm;object-fit:cover;object-position:50% 35%}
.ph figcaption{margin-top:1.6mm;font:400 6.5pt/1.3 Inter;color:#5B6B7A}
.ph figcaption b{font:700 8pt/1.3 Poppins;color:#0B2A4A;display:block}
.trip{page:orn;break-before:page;break-after:page;height:209.2mm;display:flex;flex-direction:column;position:relative}
.trip .tp{position:relative;flex:1;overflow:hidden;background:#0B2A4A}
.trip .tp+.tp{border-top:.8mm solid #0B2A4A}
.trip .tp img{width:100%;height:100%;object-fit:cover;object-position:50% 40%;display:block}
.trip .tp:first-child img{object-position:50% 8%}
.trip .tp i{position:absolute;left:8mm;bottom:5mm;font:800 15pt Poppins;font-style:normal;color:#F7F4EE;text-shadow:0 0 6px rgba(0,0,0,.55);letter-spacing:-.01em}
.trip .tpc{position:absolute;right:6mm;bottom:3mm;font:400 5.5pt Inter;color:#F7F4EE;text-shadow:0 0 4px rgba(0,0,0,.7)}
.fecho{page:orn;break-before:page;break-after:page;height:209.2mm;background:#0B2A4A;color:#F7F4EE}
.fecho img{display:block;width:148mm;height:83.3mm;object-fit:cover}
.fecho .fq{padding:16mm 18mm 0 22mm}
.fecho .fil{width:22mm;height:1.6mm;background:#F26B21;margin-bottom:8mm}
.fecho q{font:800 19pt/1.2 Poppins;quotes:"“" "”";display:block}
.capa{page:orn;break-after:page;height:209.2mm;position:relative;background:#fff;overflow:hidden}
.capa .top{height:46mm;padding:13mm 14mm 0 14mm;display:flex;justify-content:space-between;align-items:flex-start}
.capa .top img{width:58mm;height:auto;display:block}
.capa .top span{font:700 6.5pt Inter;letter-spacing:.16em;text-transform:uppercase;color:#E50505;text-align:right;line-height:1.5;padding-top:2mm}
.capa .rl{height:1.6mm;background:#E50505}
.capa .ph2{position:absolute;left:0;right:0;top:47.6mm;bottom:0;overflow:hidden;background:#000}
.capa .ph2 img{width:100%;height:100%;object-fit:cover;object-position:50% 35%}
.capa .ph2:after{content:'';position:absolute;inset:0;background:linear-gradient(#000000e6,#00000000 62%)}
.capa .ct{position:absolute;z-index:2;left:14mm;right:14mm;top:58mm;color:#fff}
.capa .ck{font:700 7pt Inter;letter-spacing:.2em;text-transform:uppercase;color:#FFA701}
.capa h1{font:700 33pt/1.02 Poppins;margin-top:4mm;letter-spacing:-.02em}
.capa .cs{font:italic 400 12pt/1.3 Gelasio,serif;margin-top:4mm;max-width:92mm;color:#fff}
.capa .ca{position:absolute;z-index:2;left:14mm;bottom:11mm;font:700 10.5pt Inter;color:#fff}
.anexo{break-before:page}
.anexo h2{font:700 17pt/1.1 Poppins;margin:1.5mm 0 4mm;text-align:left}
.tb{display:flex;gap:4mm;padding:3mm 4mm;margin-bottom:1.6mm;font:400 8pt/1.3 Inter;text-align:left;break-inside:avoid}
.tb>b{font:700 14pt/1.1 Poppins;width:23mm;flex:none}
.tb strong{display:block;font:700 9.5pt Poppins;margin-bottom:.6mm}
.n3g{display:flex;gap:3mm;margin:4mm 0 3mm}
.n3{flex:1;text-align:left}
.n3 i{display:block;height:.9mm;margin-bottom:1.6mm}
.n3 b{display:block;font:700 26pt/1 Poppins}
.n3 span{font:400 7.5pt/1.3 Inter;display:block;margin-top:1mm}
.call{background:#000;color:#fff;padding:3mm 4mm;font:400 8.2pt/1.4 Inter;text-align:left;margin-top:3mm;break-inside:avoid}
.call b{color:#FFA701}
.fs{display:flex;margin-bottom:1.2mm;background:#fff;text-align:left;break-inside:avoid}
.fh{width:30mm;flex:none;padding:1.5mm 3mm;font:700 10.5pt Poppins;display:flex;align-items:center;gap:2mm}
.fh b{font:700 15pt Poppins}
.fb{flex:1;padding:1.5mm 3mm;font:400 7.2pt/1.22 Inter;display:flex;flex-direction:column;gap:.6mm}
.fb small,.pc small{display:block;font:700 5.8pt Inter;letter-spacing:.12em;text-transform:uppercase;color:#6B6B6B}
.fb .fq{font-weight:700}
.stg{display:flex;gap:1.6mm;margin-top:2mm}
.stg div{flex:1;padding:3mm;font:400 7.4pt/1.3 Inter;text-align:left}
.stg b{display:block;font:700 9pt Poppins;margin-bottom:1mm}
.pd{display:flex;margin-bottom:2.4mm;background:#fff;text-align:left;break-inside:avoid}
.pn{width:46mm;flex:none;padding:4.5mm 4mm;font:700 10.5pt/1.15 Poppins;display:flex;align-items:center;gap:3mm}
.pn b{font:700 22pt Poppins}
.pc{flex:1;padding:4mm;font:700 9pt/1.3 Inter;display:flex;flex-direction:column;justify-content:center}
.colo{font:400 6.8pt/1.4 Inter;color:#5B6B7A;margin-top:6mm;text-align:left;border-top:.3mm solid #C9D3DD;padding-top:2.5mm}
.orn.foto img{object-fit:cover}
.orn.foto{display:block;position:relative}
.orn.foto img{display:block;width:148mm;height:98.7mm;object-fit:cover}
.orn.foto .cap{padding:6mm 14mm 0 22mm;color:#F7F4EE;font:400 7pt Inter}
.orn.foto .cap b{display:block;font:700 10pt/1.3 Poppins;margin-bottom:1.5mm}
.orn.foto .cap span{color:#9FB8D0;font-size:6.5pt;letter-spacing:.04em}
.orn.foto .mini{position:absolute;bottom:14mm;right:14mm;width:44mm}
.orn.foto .mini svg{width:44mm;height:auto}
.ab{page:ab;break-before:page;break-after:page;height:209.2mm;background:#0B2A4A;color:#F7F4EE;padding:24mm 18mm 18mm 22mm;position:relative;overflow:hidden}
.ab .lab{font:700 7.5pt Inter;letter-spacing:.22em;text-transform:uppercase;color:#F26B21}
.ab .n{font:900 118pt/1 Poppins;color:#F26B21;margin-top:20mm;letter-spacing:-.03em}
.ab h1{font:800 22pt/1.08 Poppins;text-transform:uppercase;margin-top:7mm;letter-spacing:-.01em}
.ab .sub{font:600 11pt/1.3 Inter;color:#9FB8D0;margin-top:3mm}
.ab .fil{width:22mm;height:1.6mm;background:#F26B21;margin:8mm 0}
.ab .lede{font-size:13pt;line-height:1.45;max-width:100mm;color:#E8E4DA;font-style:italic}
.tx{text-align:justify}
.tx.s1,.tx.s2,.tx.s3,.tx.s4,.tx.s5,.tx.s6,.tx.s7,.tx.s8,.tx.anexo{break-before:page}
.tx p{margin-bottom:2.6mm;orphans:3;widows:3}
.tx p.first::first-letter{float:left;font:900 38pt/.82 Poppins;color:#F26B21;padding:1.2mm 2mm 0 0}
.pq{border-left:1.2mm solid #F26B21;padding:1mm 0 1mm 5mm;margin:4.5mm 0;font:italic 400 14pt/1.3 Gelasio,serif;color:#F26B21;text-align:left;break-inside:avoid}
.fig.brk{break-inside:avoid;padding:6mm 6mm}.pl{break-inside:avoid}
.fig.brk .ft{font-size:11pt;margin-bottom:6mm}
.fig.brk .pl{padding:4.5mm 0;gap:5mm}
.fig.brk .pl b{font-size:14pt;width:32mm;padding:3mm}
.fig.brk .pl span{font-size:10.5pt;line-height:1.45}
.tx.s3 .ph img{height:42mm}
.tx.s5 .fig{padding:6mm 6mm}
.tx.s5 .bar{height:16mm}
.tx.s5 .tk em{font-size:8pt}
.tx.s5 .lg{font-size:10pt;margin-bottom:3.2mm}
.tx.s5 .lg u{width:5mm;height:5mm}
.tx.s5 .ft{font-size:10pt}
.tx.s5 .dr{margin-bottom:3.6mm}
.tx.s5 .dl{font-size:9.5pt;margin-bottom:1mm}
.tx.s5 .db{height:6.5mm}
.tx.s5 .db b{font-size:9pt;top:1.2mm}
.tx.s7 .ph+p+.ph img,.tx.s7 .ph:last-of-type img{height:84mm}
.fig{background:#EEF2F6;border-top:1.2mm solid #F26B21;padding:3.4mm 4.5mm;margin:4mm 0;break-inside:avoid;text-align:left;font-family:Inter}
.ft{font:800 8.2pt/1.25 Inter;margin-bottom:3mm}
.fonte{font:400 6.5pt Inter;color:#5B6B7A;margin-top:3mm}
.pl{display:flex;gap:3mm;padding:1.3mm 0;border-bottom:.25mm solid #C9D3DD}
.pl:last-of-type{border-bottom:none}
.pl b{font:700 10.5pt Poppins;width:22mm;flex:none;color:#fff;padding:1.2mm 2mm;align-self:flex-start}
.pl:nth-of-type(2) b{background:#019881}.pl:nth-of-type(3) b{background:#FFA701;color:#000}.pl:nth-of-type(4) b{background:#E50505}
.pl span{font:400 8.1pt/1.33 Inter}
.ng{display:grid;grid-template-columns:1fr 1fr;gap:4mm}
.nm b{display:block;font:900 24pt/1 Poppins;color:#F26B21}
.nm span{font:400 8pt/1.3 Inter;display:block;margin-top:1mm}
.bar{position:relative;height:9mm;margin-top:1mm}
.bar i{position:absolute;top:0;bottom:0}
.tk{position:relative;height:5mm;margin-bottom:3mm}
.tk em{position:absolute;font:700 6.5pt Inter;transform:translateX(-50%);font-style:normal;top:1mm}
.lg{display:flex;align-items:center;font:400 8.2pt Inter;margin-bottom:1.6mm}
.lg u{width:3.5mm;height:3.5mm;margin-right:2.5mm;flex:none}
.lg b{width:20mm;font-weight:800}
.dr{margin-bottom:2.2mm}
.dl{font:400 8pt Inter;margin-bottom:.6mm}
.db{position:relative;height:4.4mm;background:transparent}
.db i{display:block;height:100%;background:#0B2A4A}
.db b{position:absolute;top:.5mm;font:800 7.5pt Inter;margin-left:1.5mm;color:#F7F4EE}
.db i+b{left:0}
.lab2{font:700 7.5pt Inter;letter-spacing:.16em;text-transform:uppercase;color:#019881}
.anexo h2{font:800 17pt/1.1 Poppins;margin:2mm 0 6mm;text-align:left}
.tl .it{display:flex;margin-bottom:3.8mm;position:relative}
.tl .it:before{content:'';position:absolute;left:18.4mm;top:2mm;bottom:-6mm;width:.4mm;background:#0B2A4A;opacity:.25}
.tl .it:last-child:before{display:none}
.tl .d{width:15mm;font:800 10pt Poppins;color:#F26B21}
.tl .dot{width:3.4mm;height:3.4mm;border-radius:50%;background:#F26B21;margin:.6mm 4mm 0 0;flex:none;z-index:1}
.tl .t{font:400 8.2pt/1.3 Inter;text-align:left}.tl .t b{display:block;font-size:9pt}
.ft2{font:700 7.5pt Inter;letter-spacing:.2em;text-transform:uppercase;color:#5B6B7A;margin:6mm 0 2mm}
.rm{display:flex;gap:1.5mm}
.rm div{flex:1;background:#0B2A4A;color:#F7F4EE;padding:4mm 3mm;font:400 7.2pt/1.25 Inter;text-align:left;clip-path:polygon(0 0,90% 0,100% 50%,90% 100%,0 100%)}
.rm b{display:block;font:900 14pt Poppins;color:#F26B21}
.rm strong{display:block;font-size:7.8pt;margin-bottom:1mm}
/* front */
.rosto{page:front;break-after:page;height:150mm;display:flex;flex-direction:column}
.rosto .lg2{width:52mm;height:auto;display:block}
.rosto .k{font:700 7.5pt Inter;letter-spacing:.22em;text-transform:uppercase;color:#F26B21;margin-top:22mm}
.rosto h1{font:900 38pt/1 Poppins;text-transform:uppercase;margin-top:10mm;letter-spacing:-.02em}
.rosto .st{font:600 12pt/1.3 Inter;color:#5B6B7A;margin-top:6mm;max-width:90mm}
.rosto .fil{width:22mm;height:1.6mm;background:#F26B21;margin:10mm 0}
.rosto .au{margin-top:auto;font:800 11pt Inter}
.rosto .vs{margin-top:2mm;font:400 7pt Inter;color:#5B6B7A}
.dest{page:orn;break-before:page;height:209.2mm;background:#000;color:#fff;padding:0 18mm;display:flex;flex-direction:column;justify-content:center;position:relative}
.dest .rb{width:22mm;height:1.6mm;background:#E50505;margin-bottom:9mm}
.dest q{font:700 20pt/1.22 Poppins;quotes:none;display:block;text-align:left;letter-spacing:-.01em}
.dest .ds{position:absolute;left:18mm;bottom:14mm;font:700 6.5pt Inter;letter-spacing:.18em;text-transform:uppercase;color:#FFA701}
.notas{page:front;break-before:page;height:160mm}
.notas .pt{height:8.5mm;border-bottom:.35mm dotted #9FB8D0}
.notas .lab2{margin-bottom:4mm}
.sum{page:front;break-after:page;height:160mm}
.sum h2{font:800 17pt Poppins;margin-bottom:8mm}
.sum .row{display:flex;align-items:baseline;margin-bottom:4mm;font:400 9.6pt/1.3 Inter}
.sum .row b{font:900 13pt Poppins;color:#F26B21;width:11mm;flex:none}
.sum .row span{flex:1}
.sum .row i{font-style:normal;font-weight:800;margin-left:3mm}
.epi{page:front;break-after:page;height:160mm;display:flex;flex-direction:column;justify-content:center}
.epi q{font:italic 17pt/1.35 Gelasio,serif;quotes:"“" "”"}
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
    sum_rows+=f'<div class="row"><b>+</b><span>Anexo: do workshop à Jornada, método e produtos</span><i>{pg.get("anexo","")}</i></div>'
    front=f'''<section class="capa"><div class="top"><img src="img/logo_insper.png"><span>Hub<br>Cidades &amp; Longevidade</span></div><div class="rl"></div><div class="ph2"><img src="img/{CAPA}"></div><div class="ct"><div class="ck">Hub Cidades &amp; Longevidade</div><h1>{TITULO}</h1><div class="cs">{SUBTITULO}</div></div><div class="ca">Will</div></section>
<section class="rosto"><img class="lg2" src="img/logo_insper.png"><div class="k">Hub Cidades &amp; Longevidade</div><h1>{TITULO}</h1><div class="fil"></div><div class="st">{SUBTITULO}</div><div class="au">Will</div><div class="vs">Versão clássica | primeira versão para revisão</div></section>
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
        if 'do workshop à jornada' in t and 'sumário' not in t: pg['anexo']=i+1
    return pg, len(doc)
pg={}
for _ in range(16):
    render(pg,"tmp"); new,n=paginas("tmp")
    bad=[k for k in sorted(new) if k!='anexo' and new[k]%2==0 and int(k) not in FILL]
    if bad:
        FILL.add(int(bad[0])); continue
    if new==pg: break
    pg=new
render(pg,"Cidades_da_Longevidade_classica_v4")
print(pg,n)
