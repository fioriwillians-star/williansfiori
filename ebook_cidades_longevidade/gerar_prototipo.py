import subprocess, sys, pathlib
OUT = pathlib.Path(__file__).parent / "prototipo"
PALETAS = {
 "A_Endereco": dict(nome="A. Endereço (identidade CEP Lab)", ink="#0B2A4A", acc="#F26B21", paper="#F7F4EE", soft="#DCE6F0", mute="#5B6B7A"),
 "B_Verde_urbano": dict(nome="B. Verde urbano", ink="#0F3D3E", acc="#E0A526", paper="#F4F1EA", soft="#DDE8DD", mute="#587068"),
 "C_Grafite_coral": dict(nome="C. Grafite e coral", ink="#1E1E24", acc="#E4572E", paper="#F2EFEA", soft="#D9ECE9", mute="#62626B"),
}
CSS = """
@page { size: 148mm 210mm; margin: 0 }
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:'Liberation Serif','FreeSerif',serif;color:var(--ink)}
.pg{width:148mm;height:210mm;page-break-after:always;position:relative;overflow:hidden;background:var(--paper)}
.lab{font-family:'Inter',sans-serif;font-size:7.5pt;letter-spacing:.18em;text-transform:uppercase;color:var(--mute)}
h1,h2,h3{font-family:'Inter Display','Inter',sans-serif;font-weight:800;letter-spacing:-.01em}
/* abertura */
.ab{background:var(--ink);color:var(--paper);padding:22mm 16mm}
.ab .n{font-family:'Inter Display';font-weight:900;font-size:120pt;line-height:1;color:var(--acc);margin-top:30mm}
.ab h1{font-size:30pt;line-height:1.05;margin-top:6mm;text-transform:uppercase}
.ab .fil{width:22mm;height:1.6mm;background:var(--acc);margin:8mm 0}
.ab p{font-size:12.5pt;line-height:1.45;max-width:100mm;color:#E8E4DA}
.ab .lab{color:var(--acc)}
/* texto */
.tx{padding:20mm 16mm 16mm}
.tx .run{position:absolute;top:9mm;left:16mm;right:16mm;display:flex;justify-content:space-between}
.tx h2{font-size:17pt;margin:4mm 0 5mm;line-height:1.1}
.tx p{font-size:11.5pt;line-height:1.5;text-align:justify;hyphens:auto;margin-bottom:3mm}
.tx p:first-of-type::first-letter{float:left;font-family:'Inter Display';font-weight:900;font-size:40pt;line-height:.85;padding:1mm 2mm 0 0;color:var(--acc)}
.tx .folio{position:absolute;bottom:9mm;right:16mm;font-family:'Inter';font-size:8pt;color:var(--acc);font-weight:700}
.pq{border-left:1.4mm solid var(--acc);padding:2mm 0 2mm 5mm;margin:5mm 0;font-family:'Inter Display';font-weight:700;font-size:14pt;line-height:1.2}
/* pilares */
.pil{display:flex;gap:3mm;margin-top:5mm}
.pil div{flex:1;background:var(--soft);padding:5mm 3.5mm;border-top:1.2mm solid var(--acc)}
.pil b{font-family:'Inter Display';font-size:13pt;display:block;margin-bottom:2mm}
.pil span{font-size:8.8pt;line-height:1.35;display:block}
/* escala */
.esc{margin-top:6mm}
.esc .r{display:flex;align-items:center;margin-bottom:2mm;font-family:'Inter';font-size:8.5pt}
.esc .r i{display:block;height:7mm;margin-right:3mm;background:var(--ink)}
.esc .r b{width:17mm;font-weight:800}
.fonte{font-family:'Inter';font-size:6.8pt;color:var(--mute);margin-top:4mm}
/* timeline */
.tl{padding:18mm 14mm}
.tl h2{font-size:20pt;margin:3mm 0 8mm}
.tl .it{display:flex;margin-bottom:5.5mm;position:relative}
.tl .it:before{content:'';position:absolute;left:21mm;top:2mm;bottom:-8mm;width:.5mm;background:var(--ink);opacity:.25}
.tl .d{width:19mm;font-family:'Inter Display';font-weight:800;font-size:12pt;color:var(--acc)}
.tl .dot{width:4mm;height:4mm;border-radius:50%;background:var(--acc);margin:.5mm 5mm 0 0;flex:none;z-index:1}
.tl .t{font-family:'Inter';font-size:9pt;line-height:1.3}
.tl .t b{display:block;font-size:10pt}
.rm{display:flex;gap:2mm;margin-top:6mm}
.rm div{flex:1;background:var(--ink);color:var(--paper);padding:5mm 3mm;min-height:40mm;font-family:'Inter';font-size:8pt;line-height:1.3;clip-path:polygon(0 0,88% 0,100% 50%,88% 100%,0 100%)}
.rm div b{display:block;font-family:'Inter Display';color:var(--acc);font-size:16pt}
.cap{position:absolute;top:6mm;right:8mm;font-family:Inter;font-size:7pt;color:var(--acc);font-weight:700}
"""
def pages(p):
    ab = f'''<div class="pg ab"><div class="lab">Cidades da Longevidade</div><div class="n">02</div>
<h1>A autópsia urbana</h1><div class="fil"></div><p>Onde o CEP é mais importante que o DNA.</p></div>'''
    tx = f'''<div class="pg tx"><div class="run lab"><span>Cidades da Longevidade</span><span>A autópsia urbana</span></div>
<h2>O CEP como preditor de saúde</h2>
<p>O conceito de “Urbanismo Forense” não é uma metáfora acadêmica, mas uma realidade extraída do maior serviço de verificação de óbitos do mundo. Realizando entre 40 a 50 autópsias diárias, o Professor Saldiva demonstra que as causas da morte estão escritas nas ruas antes de chegarem aos órgãos.</p>
<div class="pq">O CEP de um indivíduo é um preditor de saúde mais potente que sua carga genética.</div>
<p>O desenho urbano deve ser encarado como o tratamento preventivo para doenças crônico-degenerativas que fragilizam a população. Para que o território deixe de adoecer e passe a curar, o diagnóstico deve ser estruturado em três pilares estratégicos:</p>
<div class="pil"><div><b>Casa</b><span>Acessível, adaptável e economicamente sustentável.</span></div><div><b>Percurso</b><span>A viabilidade da caminhabilidade.</span></div><div><b>Destino</b><span>A proximidade funcional.</span></div></div>
<div class="fonte">Fonte: estrutura do capítulo 2</div><div class="folio">27</div></div>'''
    dims=[("Acessibilidade e Caminhabilidade",20),("Mobilidade",15),("Proximidade Funcional",15),("Habitação para Longevidade",15),("Saúde e Serviços",15),("Conexão Social",15),("Verde, Conforto e Segurança",10)]
    rows="".join(f'<div class="r"><b>{v}%</b><i style="width:{v*4.2}mm"></i>{n}</div>' for n,v in dims)
    idx=f'''<div class="pg tx"><div class="run lab"><span>Cidades da Longevidade</span><span>O Índice de Longevidade</span></div>
<h2>Sete dimensões, uma escala de 0 a 100</h2>
<p>O Índice de Longevidade Territorial classifica a capacidade do território em promover autonomia. É composto por sete dimensões críticas, com os pesos abaixo.</p>
<div class="esc">{rows}</div>
<div class="fonte">Peso de cada dimensão no índice, em %. Fonte: capítulo 5 do texto</div><div class="folio">41</div></div>'''
    tl=f'''<div class="pg tl"><div class="lab">Versão visual</div><h2>O que já foi feito</h2>
<div class="it"><div class="d">25/09</div><div class="dot"></div><div class="t"><b>Reunião do projeto com o Insper</b>Parcerias em longevidade</div></div>
<div class="it"><div class="d">13/10</div><div class="dot"></div><div class="t"><b>Fórum Santos de Longevitalidade</b>Participação</div></div>
<div class="it"><div class="d">22/10</div><div class="dot"></div><div class="t"><b>Nasce o CEP Lab</b>Nome e manifesto: “O futuro tem endereço”</div></div>
<div class="it"><div class="d">10/11</div><div class="dot"></div><div class="t"><b>Alinhamento do painel IBA</b>Demografia, família e estrutura social</div></div>
<div class="it"><div class="d">16/11</div><div class="dot"></div><div class="t"><b>Planejamento interinstitucional</b>Saúde urbana, envelhecimento e inovação</div></div>
<div class="it"><div class="d">26/11</div><div class="dot"></div><div class="t"><b>Segundo Fórum de Longevidade do IBA</b></div></div>
<div class="it"><div class="d">01/12</div><div class="dot"></div><div class="t"><b>Seminário técnico híbrido</b>Previsto</div></div>
<div class="lab" style="margin-top:8mm">Roadmap</div>
<div class="rm"><div><b>1</b>Diagnóstico: Casa, Percurso, Destino</div><div><b>2</b>Índice de Longevidade Territorial</div><div><b>3</b>Observatório de Saúde Urbana</div><div><b>4</b>Laboratório Vivo em São Paulo</div></div>
<div class="fonte">Fonte: atas das reuniões (marcos) e estrutura do texto (roadmap)</div></div>'''
    return ab+tx+idx+tl
for k,p in PALETAS.items():
    vars_=";".join(f"--{a}:{b}" for a,b in p.items() if a!="nome")
    html=f'<!doctype html><meta charset=utf-8><style>:root{{{vars_}}}{CSS}</style>{pages(p)}'
    f=OUT/f"{k}.html"; f.write_text(html)
    subprocess.run(["google-chrome","--headless=new","--no-sandbox","--disable-gpu","--no-pdf-header-footer",f"--print-to-pdf={OUT/(k+'.pdf')}",str(f)],check=True,capture_output=True)
    subprocess.run(["pdftoppm","-r","50","-png",str(OUT/(k+'.pdf')),str(OUT/k)],check=True)
from PIL import Image
import glob
for k in PALETAS:
    ims=[Image.open(x) for x in sorted(glob.glob(str(OUT/f"{k}-*.png")))]
    w,h=ims[0].size; sheet=Image.new("RGB",(w*len(ims)+10*(len(ims)-1),h),"white")
    for i,im in enumerate(ims): sheet.paste(im,(i*(w+10),0))
    sheet.save(OUT/f"folha_{k}.png")
