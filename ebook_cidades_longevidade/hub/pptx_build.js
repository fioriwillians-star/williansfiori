const fs=require('fs');
const pptxgen=require('/tmp/claude-0/s/329774982552/scratchpad/njs/node_modules/pptxgenjs');
const {applyTheme}=require('/root/.claude/skills/synced/f7c4fdd8-80c6-4606-9416-6bf9839e3442_b87f9929-e8de-4099-8641-7dd90d8a79ff/pptx/scripts/apply_theme.js');
const d=JSON.parse(fs.readFileSync('doc.json','utf8')),S=d.sections;
const THEME={name:'Insper Hub',headFontFace:'Arial',bodyFontFace:'Calibri',colors:{dk1:'000000',lt1:'FFFFFF',dk2:'1A1A1A',lt2:'F4F4F4',accent1:'E50505',accent2:'FFA701',accent3:'00A19B',accent4:'7A4BC4',accent5:'555555',accent6:'BDBDBD',hlink:'E50505',folHlink:'555555'}};
const pres=new pptxgen();pres.layout='LAYOUT_16x9';pres.theme={headFontFace:'Arial',bodyFontFace:'Calibri'};
pres.title='Hub Cidades & Longevidade';pres.author='Insper';
const C=pres.SchemeColor;
const txt=rs=>rs.map(r=>r.t).join('').replace(/\s+/g,' ').trim();
pres.defineSlideMaster({title:'DARK',background:{color:'000000'},objects:[
 {image:{x:8.55,y:0.25,w:1.2,h:0.36,path:'img/logo_insper.png'}}],
 slideNumber:{x:9.3,y:5.3,color:'BDBDBD',fontSize:9,fontFace:'Arial'}});
pres.defineSlideMaster({title:'LIGHT',background:{color:'FFFFFF'},objects:[
 {rect:{x:0,y:0,w:10,h:0.08,fill:{color:'E50505'}}},
 {text:{text:'HUB CIDADES & LONGEVIDADE',options:{x:0.5,y:5.28,w:5,h:0.25,fontSize:8,fontFace:'Arial',color:'555555',bold:true,charSpacing:2,margin:0}}}],
 slideNumber:{x:9.2,y:5.28,color:'E50505',fontSize:9,fontFace:'Arial',bold:true}});
const T=(s,t,o)=>s.addText(t,Object.assign({isTextBox:true,margin:0,fontFace:'Arial'},o));
function title(s,kick,t){T(s,kick.toUpperCase(),{x:0.5,y:0.3,w:8,h:0.25,fontSize:10,bold:true,color:'E50505',charSpacing:3});
 T(s,t,{x:0.5,y:0.55,w:9,h:0.8,fontSize:26,bold:true,color:'000000',valign:'top',fit:'shrink'});}
function dark(kick,t,notes){const s=pres.addSlide({masterName:'DARK'});return s;}
const cardTitle=it=>txt(it.title).replace(/\s+[—–]\s+.*$/,'');
let n=0;

// 1 capa
let s=pres.addSlide({masterName:'DARK'});
s.addImage({path:'img/01_capa_aerea_sp.jpg',x:5.6,y:0,w:4.4,h:5.625,sizing:{type:'cover',w:4.4,h:5.625}});
s.addShape(pres.shapes.RECTANGLE,{x:0,y:0,w:5.6,h:5.625,fill:{color:'000000'}});
s.addImage({path:'img/logo_insper.png',x:0.5,y:0.45,w:1.6,h:0.48});
T(s,'CIDADES & LONGEVIDADE',{x:0.5,y:2.0,w:4.8,h:0.3,fontSize:11,bold:true,color:'E50505',charSpacing:4});
T(s,'Hub Cidades & Longevidade',{x:0.5,y:2.35,w:4.9,h:1.2,fontSize:34,bold:true,color:'FFFFFF',valign:'top'});
T(s,'Da construção coletiva à agenda de pesquisa aplicada',{x:0.5,y:3.65,w:4.8,h:0.7,fontSize:16,italic:true,color:'FFA701',valign:'top'});
T(s,'Realização: Centro de Estudos das Cidades | Insper',{x:0.5,y:4.9,w:4.8,h:0.3,fontSize:10,color:'BDBDBD'});
s.addNotes('Versão condensada do e-book. Imagem da capa gerada por IA. [Apoio institucional: logos a definir]');

// 2 pergunta
s=pres.addSlide({masterName:'DARK'});
T(s,S[10].label,{x:0.7,y:1.0,w:8,h:0.3,fontSize:11,bold:true,color:'FFA701',charSpacing:3});
T(s,txt(S[10].r),{x:0.7,y:1.5,w:8.4,h:2.6,fontSize:26,bold:true,color:'FFFFFF',valign:'top',fit:'shrink'});
s.addShape(pres.shapes.RECTANGLE,{x:0.7,y:4.4,w:1.2,h:0.06,fill:{color:'E50505'}});
s.addNotes('Capítulo Introdução. Pergunta orientadora do Hub, citada na íntegra do e-book.');

// 3 grafico
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Introdução','O desafio da longevidade é também urbano');
const yrs=['1900','1950','1980','2000','2026','2030','2040','2050'],vals=[0.7,2.2,7,15.2,34,41,55,66];
s.addChart(pres.charts.BAR,[{name:'População 60+ (milhões)',labels:yrs,values:vals}],{x:0.5,y:1.5,w:9,h:3.5,barDir:'col',chartColors:['E50505'],showTitle:true,title:'População 60+ no Brasil, em milhões (1900-2050)',titleFontSize:12,titleFontFace:'Arial',titleColor:'000000',showValue:true,dataLabelPosition:'outEnd',dataLabelFontSize:10,dataLabelFontFace:'Arial',dataLabelFormatCode:'0.#',catAxisLabelColor:'555555',catAxisLabelFontFace:'Arial',valAxisHidden:true,valGridLine:{style:'none'},catGridLine:{style:'none'},showLegend:false,barGapWidthPct:60});
T(s,'Fonte: Instituto Brasileiro de Geografia e Estatística (IBGE). Casas decimais dos rótulos a confirmar com a fonte.',{x:0.5,y:5.0,w:8,h:0.2,fontSize:8,color:'555555'});
s.addNotes('Valores do gráfico do e-book (rótulos truncados na origem: confirmar decimais com o IBGE).');

// 4 quatro eixos
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Parte I','Quatro eixos de investigação');
const ex=S.filter(b=>b.t==='eixo');
ex.forEach((e,i)=>{const x=0.5+i*2.3;
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.6,w:2.15,h:3.3,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.6,w:2.15,h:0.06,fill:{color:'E50505'}});
 T(s,e.num,{x:x+0.15,y:1.75,w:1.8,h:0.7,fontSize:38,bold:true,color:'E50505'});
 T(s,e.title,{x:x+0.15,y:2.5,w:1.85,h:1.1,fontSize:14,bold:true,color:'000000',valign:'top',fit:'shrink'});
 T(s,e.sub,{x:x+0.15,y:3.65,w:1.85,h:1.1,fontSize:10.5,italic:true,color:'555555',valign:'top',fit:'shrink'});});
s.addNotes('Os quatro eixos temáticos, conforme a Parte I do e-book.');

// 5 oficinas
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Como o Hub foi construído','Quatro oficinas, do Centro à sociedade');
[S[71],S[72]].forEach((o,i)=>{const x=0.5+i*4.6;
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.6,w:4.4,h:3.4,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.6,w:0.07,h:3.4,fill:{color:'E50505'}});
 T(s,o.title,{x:x+0.3,y:1.75,w:3.9,h:0.4,fontSize:18,bold:true,color:'E50505'});
 T(s,o.sub,{x:x+0.3,y:2.2,w:3.9,h:0.7,fontSize:12,bold:true,color:'000000',valign:'top',fit:'shrink'});
 T(s,txt(o.r),{x:x+0.3,y:2.95,w:3.9,h:1.95,fontSize:11,color:'333333',valign:'top',fit:'shrink'});});
s.addNotes('Capítulo "O Hub Cidades & Longevidade", seção Ferramentas: da pergunta à proposta.');

// 6 instrumentos + material
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Ferramentas','Da pergunta à proposta');
T(s,S[35].title,{x:0.5,y:1.5,w:9,h:0.3,fontSize:13,bold:true,color:'000000'});
S[35].steps.forEach((st,i)=>{const x=0.5+i*3.05;
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.9,w:2.85,h:0.8,fill:{color:i===1?'000000':'E50505'}});
 T(s,st,{x:x+0.1,y:1.9,w:2.65,h:0.8,fontSize:14,bold:true,color:'FFFFFF',align:'center',valign:'middle'});});
T(s,'Material padronizado entregue por eixo',{x:0.5,y:3.0,w:9,h:0.3,fontSize:13,bold:true,color:'000000'});
S[74].items.forEach((m,i)=>{const x=0.5+i*1.85;
 s.addShape(pres.shapes.RECTANGLE,{x,y:3.4,w:1.75,h:1.6,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y:3.4,w:1.75,h:0.05,fill:{color:'E50505'}});
 T(s,m.n,{x:x+0.1,y:3.5,w:0.5,h:0.4,fontSize:20,bold:true,color:'E50505'});
 T(s,m.b,{x:x+0.1,y:3.9,w:1.55,h:0.4,fontSize:10.5,bold:true,valign:'top',fit:'shrink'});
 T(s,m.s,{x:x+0.1,y:4.3,w:1.55,h:0.65,fontSize:9,color:'555555',valign:'top',fit:'shrink'});});
s.addNotes('Três instrumentos das oficinas e material padronizado por eixo, conforme o e-book.');

// 7 divisor parte I
s=pres.addSlide({masterName:'DARK'});
s.addImage({path:S[76].img.src,x:0,y:0,w:10,h:5.625,sizing:{type:'cover',w:10,h:5.625},transparency:55});
T(s,'PARTE I',{x:0.7,y:2.0,w:8,h:0.3,fontSize:12,bold:true,color:'FFA701',charSpacing:4});
T(s,S[76].title,{x:0.7,y:2.4,w:8.2,h:1.5,fontSize:34,bold:true,color:'FFFFFF',valign:'top'});
T(s,S[76].cap,{x:0.7,y:5.1,w:6,h:0.2,fontSize:8,color:'BDBDBD'});
s.addNotes('Divisor da Parte I. Imagem ilustrativa gerada por IA.');

// 8-11 eixos
const cardIdx=[103,132,158,186];
ex.forEach((e,i)=>{
 s=pres.addSlide({masterName:'LIGHT'});
 s.addShape(pres.shapes.RECTANGLE,{x:0,y:0.08,w:4.2,h:5.545,fill:{color:'000000'}});
 T(s,'EIXO '+e.num,{x:0.5,y:0.6,w:3.4,h:0.3,fontSize:12,bold:true,color:'E50505',charSpacing:4});
 T(s,e.title,{x:0.5,y:0.95,w:3.3,h:1.4,fontSize:22,bold:true,color:'FFFFFF',valign:'top',fit:'shrink'});
 T(s,e.sub,{x:0.5,y:2.4,w:3.3,h:0.7,fontSize:12,italic:true,color:'FFA701',valign:'top',fit:'shrink'});
 T(s,'PERGUNTA ORIENTADORA',{x:0.5,y:3.3,w:3.3,h:0.25,fontSize:9,bold:true,color:'E50505',charSpacing:2});
 T(s,e.perg,{x:0.5,y:3.6,w:3.3,h:1.5,fontSize:12,bold:true,color:'FFFFFF',valign:'top',fit:'shrink'});
 T(s,'TRÊS PROPOSTAS',{x:4.7,y:0.4,w:5,h:0.25,fontSize:10,bold:true,color:'E50505',charSpacing:3});
 S[cardIdx[i]].items.forEach((it,k)=>{const y=0.85+k*1.45;
  s.addShape(pres.shapes.RECTANGLE,{x:4.7,y,w:4.8,h:1.3,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
  s.addShape(pres.shapes.RECTANGLE,{x:4.7,y,w:0.06,h:1.3,fill:{color:'E50505'}});
  T(s,it.n,{x:4.9,y,w:0.5,h:1.3,fontSize:28,bold:true,color:'E50505',valign:'middle'});
  T(s,cardTitle(it),{x:5.5,y:y+0.1,w:3.85,h:1.1,fontSize:14,bold:true,color:'000000',valign:'middle',fit:'shrink'});});
 s.addNotes('Eixo '+e.num+': resumo das três propostas. O detalhamento (debate, RE-AIM e bases legais) está no e-book.');
});

// 12 CRI Norte
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Parte I','Imersão no CRI Norte');
s.addImage({path:'img/image3.jpg',x:5.3,y:1.5,w:4.2,h:2.2,sizing:{type:'cover',w:4.2,h:2.2}});
T(s,'Aula de dança no Centro de Convivência no CRI Zona Norte.',{x:5.3,y:3.75,w:4.2,h:0.3,fontSize:8,color:'555555',valign:'top'});
[['20 mil','pessoas atendidas por mês'],['16 + 8','especialidades médicas e não médicas'],['210+','colaboradores na equipe integrada']].forEach((k,i)=>{const y=1.5+i*1.15;
 s.addShape(pres.shapes.RECTANGLE,{x:0.5,y,w:4.5,h:1.0,fill:{color:'000000'}});
 T(s,k[0],{x:0.7,y,w:1.9,h:1.0,fontSize:30,bold:true,color:'E50505',valign:'middle'});
 T(s,k[1],{x:2.6,y,w:2.3,h:1.0,fontSize:12,color:'FFFFFF',valign:'middle'});});
T(s,'Atendimento por duas portas de entrada: Rede SUS e Centro de Convivência.',{x:5.3,y:4.2,w:4.2,h:0.8,fontSize:11,color:'333333',valign:'top'});
s.addNotes('Imersão de 15 de setembro no Centro de Referência do Idoso da Zona Norte (AME CRI Norte), em São Paulo. Números do e-book.');

// 13 simulador
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Parte I','Simulador de envelhecimento: o poder da empatia');
S[202].items.forEach((m,i)=>{const x=0.5+i*3.05;
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.7,w:2.9,h:2.6,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y:1.7,w:2.9,h:0.06,fill:{color:'E50505'}});
 T(s,m.b,{x:x+0.2,y:1.95,w:2.5,h:0.4,fontSize:16,bold:true,color:'E50505',charSpacing:2});
 T(s,m.s,{x:x+0.2,y:2.5,w:2.5,h:1.7,fontSize:13,color:'000000',valign:'top',fit:'shrink'});});
s.addNotes('Experiência do Simulador de Envelhecimento durante a imersão no CRI Norte.');

// 14 divisor parte II
s=pres.addSlide({masterName:'DARK'});
s.addImage({path:S[205].img.src,x:0,y:0,w:10,h:5.625,sizing:{type:'cover',w:10,h:5.625},transparency:50});
T(s,'PARTE II',{x:0.7,y:2.0,w:8,h:0.3,fontSize:12,bold:true,color:'FFA701',charSpacing:4});
T(s,S[205].title,{x:0.7,y:2.4,w:8.2,h:1.2,fontSize:36,bold:true,color:'FFFFFF',valign:'top'});
T(s,S[205].cap,{x:0.7,y:5.1,w:8,h:0.2,fontSize:8,color:'BDBDBD'});
s.addNotes('Divisor da Parte II.');

// 15 quatro linhas
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Workshop de consolidação','Quatro linhas de pesquisa para uma cidade que envelhece');
S[260].items.forEach((it,i)=>{const x=0.5+(i%2)*4.6,y=1.55+Math.floor(i/2)*1.8;
 s.addShape(pres.shapes.RECTANGLE,{x,y,w:4.4,h:1.65,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y,w:4.4,h:0.05,fill:{color:'E50505'}});
 T(s,it.n,{x:x+0.15,y:y+0.15,w:0.5,h:0.5,fontSize:26,bold:true,color:'E50505'});
 T(s,cardTitle(it),{x:x+0.75,y:y+0.15,w:3.5,h:0.55,fontSize:13,bold:true,valign:'top',fit:'shrink'});
 const m=it.title.find(r=>r.i);
 T(s,m?m.t:'',{x:x+0.75,y:y+0.8,w:3.5,h:0.3,fontSize:10,italic:true,color:'E50505'});});
s.addNotes('O objetivo não é criar política pública, mas torná-la possível. O Hub gera a evidência a partir da qual podem agir gestores públicos, investidores e empreendedores.');

// 16 roadmap
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Roadmap','Três anos, entregas concretas a cada etapa');
const R=S[263];const hdr=['',...R.head].map((h,i)=>({text:h,options:{bold:true,color:i===3?'E50505':'000000',fill:{color:i===3?'FDECEC':'FFFFFF'},align:'center',fontSize:10,fontFace:'Arial'}}));
const rows=[hdr,...R.rows.map(r=>[{text:r.l,options:{bold:true,fill:{color:'F4F4F4'},fontSize:10,fontFace:'Arial'}},...r.c.map(c=>({text:c,options:{fill:{color:'F4F4F4'},fontSize:10,fontFace:'Calibri',align:'center'}}))])];
s.addTable(rows,{x:0.5,y:1.4,w:9,colW:[1.8,2.4,2.4,2.4],border:{type:'solid',color:'FFFFFF',pt:3},valign:'middle',rowH:[0.4,0.62,0.62,0.62,0.62]});
s.addShape(pres.shapes.RECTANGLE,{x:0.5,y:4.7,w:9,h:0.5,fill:{color:'000000'}});
T(s,txt(S[264].r),{x:0.7,y:4.7,w:8.6,h:0.5,fontSize:12,color:'FFFFFF',valign:'middle',fit:'shrink'});
s.addNotes('Roadmap de três anos e meta do Hub no Ano 3, conforme o e-book.');

// 17 financiamento
s=pres.addSlide({masterName:'LIGHT'});
title(s,'Sustentabilidade','Um modelo para financiar e sustentar o trabalho');
T(s,txt(S[266].r),{x:0.5,y:1.4,w:9,h:0.6,fontSize:12,color:'333333',valign:'top',fit:'shrink'});
S[267].items.forEach((m,i)=>{const x=0.5+(i%3)*3.05,y=2.15+Math.floor(i/3)*1.55;
 s.addShape(pres.shapes.RECTANGLE,{x,y,w:2.9,h:1.4,fill:{color:'F4F4F4'},line:{color:'F4F4F4'}});
 s.addShape(pres.shapes.RECTANGLE,{x,y,w:2.9,h:0.05,fill:{color:'E50505'}});
 T(s,m.b,{x:x+0.15,y:y+0.15,w:2.6,h:0.35,fontSize:12.5,bold:true,valign:'top',fit:'shrink'});
 T(s,m.s,{x:x+0.15,y:y+0.55,w:2.6,h:0.8,fontSize:10.5,color:'333333',valign:'top',fit:'shrink'});});
s.addNotes('Inspiração em consórcios universitários de pesquisa, como o MIT Media Lab.');

// 18 resultados e proximos passos
s=pres.addSlide({masterName:'DARK'});
T(s,'ENCERRAMENTO',{x:0.7,y:0.5,w:8,h:0.3,fontSize:11,bold:true,color:'E50505',charSpacing:4});
T(s,'Próximos passos',{x:0.7,y:0.85,w:8,h:0.6,fontSize:28,bold:true,color:'FFFFFF'});
S[308].items.forEach((it,i)=>{const y=1.7+i*0.8;
 s.addShape(pres.shapes.RECTANGLE,{x:0.7,y,w:5.2,h:0.65,fill:{color:'1A1A1A'}});
 T(s,it.n,{x:0.85,y,w:0.5,h:0.65,fontSize:22,bold:true,color:'E50505',valign:'middle'});
 T(s,txt(it.title).replace(/\s—\s/,': '),{x:1.4,y,w:4.4,h:0.65,fontSize:12,color:'FFFFFF',valign:'middle',fit:'shrink'});});
T(s,S[309].title,{x:6.4,y:1.7,w:3.2,h:0.5,fontSize:11,bold:true,color:'FFA701',valign:'top'});
S[309].items.forEach((k,i)=>{const y=2.3+i*1.2;
 T(s,k.b,{x:6.4,y,w:3.2,h:0.7,fontSize:40,bold:true,color:'E50505'});
 T(s,k.s,{x:6.4,y:y+0.7,w:3.2,h:0.3,fontSize:11,color:'FFFFFF'});});
s.addNotes('Próximos passos e avaliação dos participantes do workshop. O formato e o público do curso ainda estão por confirmar, como no e-book.');

// 19 fecho
s=pres.addSlide({masterName:'DARK'});
s.addImage({path:S[314].img.src,x:0,y:0,w:10,h:5.625,sizing:{type:'cover',w:10,h:5.625},transparency:35});
s.addShape(pres.shapes.RECTANGLE,{x:0.5,y:3.3,w:9,h:1.7,fill:{color:'000000',transparency:20}});
T(s,S[314].text,{x:0.8,y:3.3,w:8.4,h:1.7,fontSize:26,bold:true,color:'FFFFFF',valign:'middle',fit:'shrink'});
s.addNotes('Frase de fecho do e-book. Imagem ilustrativa gerada por IA.');

pres.writeFile({fileName:'Hub_Cidades_Longevidade_versao_PPT.pptx'}).then(()=>applyTheme('Hub_Cidades_Longevidade_versao_PPT.pptx',THEME)).then(()=>console.log('ok'));
