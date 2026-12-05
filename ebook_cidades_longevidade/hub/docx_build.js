const fs = require('fs');
const D = require('/opt/node-tools/node_modules/docx');
const { Document, Packer, Paragraph, TextRun, ImageRun, Table, TableRow, TableCell, WidthType, ShadingType,
  BorderStyle, AlignmentType, HeadingLevel, Header, Footer, PageNumber, TableOfContents, LevelFormat,
  PageBreak, VerticalAlign, SectionType, TableLayoutType } = D;

const doc = JSON.parse(fs.readFileSync('doc.json', 'utf8'));
const RED = 'E50505', BLACK = '000000', SOFT = 'F4F4F4', AMBER = 'FFA701', GRAY = '555555';
const W = 9412; // largura útil em DXA (A4, margens 2,2 cm)
const BODY = 'Cambria', HEAD = 'Arial';
const NONE = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const noBorders = { top: NONE, bottom: NONE, left: NONE, right: NONE };

// ---------- inline ----------
function tr(r, base = {}) {
  const o = Object.assign({ font: BODY, size: 22 }, base);
  if (r.b) o.bold = true;
  if (r.i) o.italics = true;
  if (r.nm) { o.color = RED; o.font = HEAD; o.size = (base.size || 22) - 2; o.bold = true; }
  if (r.mk) o.shading = { type: ShadingType.CLEAR, fill: 'FFFF00', color: 'auto' };
  return new TextRun(Object.assign({ text: r.t }, o));
}
const runsOf = (rs, base) => rs.map(r => tr(r, base));
const txt = (t, base = {}) => new TextRun(Object.assign({ text: t, font: BODY, size: 22 }, base));

function P(rs, opts = {}) {
  return new Paragraph(Object.assign({ children: Array.isArray(rs) && rs[0] && rs[0].t !== undefined ? runsOf(rs, opts.run) : rs,
    spacing: { after: 140, line: 300 }, alignment: AlignmentType.JUSTIFIED }, opts.p || {}));
}

// ---------- caixas ----------
function cell(children, o = {}) {
  const border = { top: NONE, bottom: NONE, right: NONE, left: NONE };
  if (o.left) border.left = { style: BorderStyle.SINGLE, size: 36, color: o.left };
  if (o.top) border.top = { style: BorderStyle.SINGLE, size: 18, color: o.top };
  return new TableCell({
    children, width: { size: o.w || W, type: WidthType.DXA }, borders: border,
    shading: o.fill ? { type: ShadingType.CLEAR, fill: o.fill, color: 'auto' } : undefined,
    margins: { top: o.mt ?? 140, bottom: o.mb ?? 140, left: o.ml ?? 200, right: o.mr ?? 200 },
    verticalAlign: o.va || VerticalAlign.TOP, columnSpan: o.span,
  });
}
function table(rows, cols) {
  return new Table({ width: { size: cols.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: cols, rows,
    layout: TableLayoutType.FIXED, borders: { top: NONE, bottom: NONE, left: NONE, right: NONE, insideHorizontal: NONE, insideVertical: NONE } });
}
const gap = (n = 120) => new Paragraph({ spacing: { after: n }, children: [] });
const box = (children, o = {}) => [table([new TableRow({ cantSplit: o.cantSplit !== false, children: [cell(children, Object.assign({ fill: SOFT, left: RED }, o))] })], [W]), gap(160)];
const lab = (t, color = RED) => new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: t.toUpperCase(), font: HEAD, size: 15, bold: true, color, characterSpacing: 30 })] });
const strongP = (t, o = {}) => new Paragraph({ spacing: { after: o.after ?? 80 }, keepNext: o.keepNext, children: [new TextRun({ text: t, font: HEAD, size: o.size || 20, bold: true, color: o.color || BLACK })] });

// ---------- imagens ----------
function imgRun(im, maxW, maxH) {
  let w = maxW, h = Math.round(maxW * im.h / im.w);
  if (h > maxH) { h = maxH; w = Math.round(maxH * im.w / im.h); }
  const type = im.src.endsWith('.png') ? 'png' : 'jpg';
  return new ImageRun({ type, data: fs.readFileSync(im.src), transformation: { width: w, height: h },
    altText: { title: 'imagem', description: 'imagem do e-book', name: 'imagem' } });
}
function figure(imgs, cap) {
  const out = [];
  if (imgs.length === 2) {
    out.push(table([new TableRow({ children: imgs.map(im => cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [imgRun(im, 290, 200)] })], { w: W / 2, mt: 0, mb: 0, ml: 40, mr: 40 })) })], [W / 2, W / 2]));
  } else {
    out.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 120, after: 60 }, keepNext: !!cap, children: [imgRun(imgs[0], 580, 360)] }));
  }
  if (cap) out.push(new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: cap, font: HEAD, size: 16, color: GRAY })] }));
  else out.push(gap(120));
  return out;
}

// ---------- blocos ----------
function block(b) {
  switch (b.t) {
    case 'chapter': {
      const o = [];
      if (b.label) o.push(lab(b.label));
      o.push(new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [new TextRun({ text: b.title })] }));
      return o.length === 2 ? [new Paragraph({ pageBreakBefore: true, spacing: { after: 40 }, children: [new TextRun({ text: b.label.toUpperCase(), font: HEAD, size: 15, bold: true, color: RED, characterSpacing: 30 })] }),
        new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: b.title })] })] : [o[0]];
    }
    case 'h2': return [new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun({ text: b.text })] })];
    case 'h3': return [new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun({ text: b.text })] })];
    case 'p': return [P(b.r)];
    case 'note': return [new Paragraph({ spacing: { before: 300, after: 100 }, border: { top: { style: BorderStyle.SINGLE, size: 4, color: 'BDBDBD', space: 6 } }, children: runsOf(b.r, { size: 16, color: GRAY, font: HEAD }) })];
    case 'pessoa': return [
      new Paragraph({ heading: HeadingLevel.HEADING_3, keepNext: true, spacing: { before: 280, after: 20 }, border: { left: { style: BorderStyle.SINGLE, size: 36, color: RED, space: 8 } }, children: [new TextRun({ text: b.name })] }),
      new Paragraph({ keepNext: true, spacing: { after: 120 }, border: { left: { style: BorderStyle.SINGLE, size: 36, color: RED, space: 8 } }, children: [new TextRun({ text: b.role, font: HEAD, size: 16, color: GRAY })] })];
    case 'portrait': return [new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 }, children: [imgRun(b, 200, 230)] })];
    case 'figure': return figure(b.imgs, b.cap);
    case 'chart': return box([strongP('População 60+ no Brasil, em milhões (1900-2050)', { size: 18, after: 100 }),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [imgRun({ src: 'img/chart_pop60.png', w: 1600, h: 520 }, 560, 200)] }),
      new Paragraph({ children: [new TextRun({ text: 'Fonte: Instituto Brasileiro de Geografia e Estatística (IBGE).', font: HEAD, size: 14, color: GRAY })] })], { top: RED, left: undefined });
    case 'ul': return b.items.map(r => new Paragraph({ numbering: { reference: 'bul', level: 0 }, spacing: { after: 80 }, children: runsOf(r) }));
    case 'quote': {
      const kids = [new Paragraph({ spacing: { after: 20 }, children: [new TextRun({ text: '“', font: HEAD, size: 56, bold: true, color: RED })] }),
        new Paragraph({ spacing: { after: 60 }, children: runsOf(b.r, { italics: true, size: 24, color: b.fim ? 'FFFFFF' : BLACK }) })];
      if (b.at) kids.push(new Paragraph({ children: [new TextRun({ text: b.at.toUpperCase(), font: HEAD, size: 14, bold: true, color: RED, characterSpacing: 20 })] }));
      return box(kids, { fill: b.fim ? BLACK : SOFT });
    }
    case 'perg': {
      const k = [];
      if (b.label) k.push(lab(b.label, AMBER));
      k.push(new Paragraph({ children: runsOf(b.r, { font: HEAD, size: 22, bold: true, color: 'FFFFFF' }) }));
      return box(k, { fill: BLACK });
    }
    case 'cards': {
      const out = [];
      if (b.title) out.push(strongP(b.title, { size: 20, keepNext: true }));
      const rows = b.items.map(it => new TableRow({ cantSplit: true, children: [
        cell([new Paragraph({ children: [new TextRun({ text: it.n, font: HEAD, size: 40, bold: true, color: RED })] })], { w: 700, fill: SOFT, top: RED, mt: 100, mb: 100 }),
        cell([new Paragraph({ spacing: { after: it.body.length ? 40 : 0 }, children: runsOf(it.title, { font: HEAD, size: 19, bold: true }) })]
          .concat(it.body.map(r => new Paragraph({ spacing: { after: 40 }, children: runsOf(r, { font: HEAD, size: 18 }) }))), { w: W - 700, fill: SOFT, top: RED, mt: 100, mb: 100 })] }));
      out.push(table(rows.flatMap((r, i) => [r]), [700, W - 700]));
      if (b.foot) out.push(new Paragraph({ spacing: { before: 80, after: 120 }, children: [new TextRun({ text: b.foot, font: BODY, italics: true, size: 20 })] }));
      out.push(gap(120)); return out;
    }
    case 'chk': {
      const k = [];
      if (b.title) k.push(strongP(b.title, { size: 20 }));
      b.items.forEach(r => k.push(new Paragraph({ numbering: { reference: b.kind === 'icones' ? 'sq' : 'chk', level: 0 }, spacing: { after: 80 }, children: runsOf(r, { font: HEAD, size: 19 }) })));
      return box(k, { top: RED, left: undefined, cantSplit: false });
    }
    case 'nums': {
      const n = b.items.length, w = Math.floor((W - 0) / n);
      const k = [];
      if (b.title) k.push(lab(b.title, AMBER));
      const t = table([new TableRow({ children: b.items.map(it => cell([
        new Paragraph({ children: [new TextRun({ text: it.b, font: HEAD, size: 52, bold: true, color: RED })] }),
        new Paragraph({ children: [new TextRun({ text: it.s, font: HEAD, size: 18, color: 'FFFFFF' })] })], { w, fill: BLACK })) })], b.items.map(() => w));
      return k.length ? [table([new TableRow({ children: [cell(k, { fill: BLACK, mb: 0 })] })], [W]), t, gap(160)] : [t, gap(160)];
    }
    case 'flux': {
      const out = []; if (b.title) out.push(strongP(b.title, { size: 20, keepNext: true }));
      const per = 4; const rows = [];
      for (let i = 0; i < b.steps.length; i += per) {
        const sl = b.steps.slice(i, i + per); const w = Math.floor(W / per);
        const cells = sl.map((s, j) => cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: s + (i + j < b.steps.length - 1 ? '  →' : ''), font: HEAD, size: 18, bold: true, color: 'FFFFFF' })] })],
          { w, fill: (i + j) % 2 ? BLACK : RED, mt: 140, mb: 140, va: VerticalAlign.CENTER, ml: 80, mr: 80 }));
        while (cells.length < per) cells.push(cell([new Paragraph({ children: [] })], { w, mt: 0, mb: 0 }));
        rows.push(new TableRow({ cantSplit: true, children: cells }));
      }
      out.push(table(rows, Array(per).fill(Math.floor(W / per)))); out.push(gap(160)); return out;
    }
    case 'tline': {
      const out = []; if (b.title) out.push(strongP(b.title, { size: 20, keepNext: true }));
      out.push(table(b.rows.map(r => new TableRow({ cantSplit: true, children: [
        cell([new Paragraph({ children: [new TextRun({ text: r.d, font: HEAD, size: 18, bold: true, color: RED })] })], { w: 1800, mt: 50, mb: 50, left: RED, ml: 160 }),
        cell([new Paragraph({ children: [new TextRun({ text: r.s, font: HEAD, size: 18 })] })], { w: W - 1800, mt: 50, mb: 50 })] })), [1800, W - 1800]));
      out.push(gap(160)); return out;
    }
    case 'cdd': {
      const rows = []; const w = Math.floor(W / 2);
      for (let i = 0; i < b.items.length; i += 2) {
        rows.push(new TableRow({ cantSplit: true, children: b.items.slice(i, i + 2).map(it => cell([
          new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: it.b, font: HEAD, size: 19, bold: true })] }),
          new Paragraph({ children: [new TextRun({ text: it.s, font: HEAD, size: 17 })] })], { w, fill: SOFT, top: RED })) }));
      }
      return [table(rows, [w, w]), gap(160)];
    }
    case 'meta': return box([new Paragraph({ children: runsOf(b.r, { font: HEAD, size: 20, color: 'FFFFFF' }).map(x => x) })], { fill: BLACK });
    case 'c3': {
      const w = Math.floor(W / 3);
      return [table([new TableRow({ cantSplit: true, children: b.items.map(it => cell([
        new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: it.b, font: HEAD, size: 19, bold: true })] }),
        new Paragraph({ children: [new TextRun({ text: it.s, font: HEAD, size: 17 })] })], { w, fill: SOFT, top: RED, ml: 120, mr: 120 })) })], [w, w, w]), gap(160)];
    }
    case 'ofi': return box([new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: b.title, font: HEAD, size: 24, bold: true, color: RED })] }),
      new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: b.sub, font: BODY, size: 20, bold: true, italics: true })] }),
      new Paragraph({ children: runsOf(b.r, { italics: true, size: 20 }) })]);
    case 'mps': return [table(b.items.map(it => new TableRow({ cantSplit: true, children: [
      cell([new Paragraph({ children: [new TextRun({ text: it.n, font: HEAD, size: 32, bold: true, color: RED })] })], { w: 600, fill: SOFT, top: RED, mt: 80, mb: 80 }),
      cell([new Paragraph({ children: [new TextRun({ text: it.b, font: HEAD, size: 19, bold: true })] }), new Paragraph({ children: [new TextRun({ text: it.s, font: HEAD, size: 17, color: '333333' })] })], { w: W - 600, fill: SOFT, top: RED, mt: 80, mb: 80 })] })), [600, W - 600]), gap(160)];
    case 'sims': {
      const w = Math.floor(W / 3);
      return [table([new TableRow({ cantSplit: true, children: b.items.map(it => cell([
        new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: it.b, font: HEAD, size: 17, bold: true, color: RED, characterSpacing: 20 })] }),
        new Paragraph({ children: [new TextRun({ text: it.s, font: HEAD, size: 17 })] })], { w, fill: SOFT, top: RED })) })], [w, w, w]), gap(160)];
    }
    case 'road': {
      const cw = Math.floor((W - 1700) / 3); const cols = [1700, cw, cw, cw];
      const head = new TableRow({ tableHeader: true, children: ['', ...b.head].map((h, i) => cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: h, font: HEAD, size: 16, bold: true, color: i === 3 ? RED : BLACK })] })], { w: cols[i], fill: i === 3 ? 'FDECEC' : undefined, mt: 80, mb: 80 })) });
      const rows = b.rows.map(r => new TableRow({ cantSplit: true, children: [
        cell([new Paragraph({ children: [new TextRun({ text: r.l, font: HEAD, size: 18, bold: true })] })], { w: 1700, fill: SOFT, va: VerticalAlign.CENTER }),
        ...r.c.map((c, i) => cell([new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ text: '● ', font: HEAD, size: 16 + i * 4, color: RED }), new TextRun({ text: c, font: HEAD, size: 17 })] })], { w: cw, fill: SOFT, va: VerticalAlign.CENTER })) ] }));
      return [table([head, ...rows], cols), gap(160)];
    }
    case 'parte': {
      return [
        new Paragraph({ pageBreakBefore: true, spacing: { after: 160 }, children: [imgRun(b.img, 600, 340)] }),
        new Paragraph({ spacing: { after: 40 }, children: [new TextRun({ text: b.label.toUpperCase(), font: HEAD, size: 18, bold: true, color: RED, characterSpacing: 40 })] }),
        new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text: b.title })] }),
        new Paragraph({ children: [new TextRun({ text: b.cap, font: HEAD, size: 14, color: GRAY })] })];
    }
    case 'eixo': {
      const k = [
        new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: 'EIXO ' + b.num, font: HEAD, size: 24, bold: true, color: RED, characterSpacing: 60 })] }),
        new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 200, after: 120 }, children: [new TextRun({ text: b.title, color: 'FFFFFF' })] }),
        new Paragraph({ spacing: { after: 400 }, children: [new TextRun({ text: b.sub, font: BODY, size: 26, italics: true, color: AMBER })] }),
        lab('Pergunta orientadora', RED),
        new Paragraph({ children: [new TextRun({ text: b.perg, font: HEAD, size: 24, bold: true, color: 'FFFFFF' })] })];
      return [new Paragraph({ pageBreakBefore: true, spacing: { after: 0 }, children: [] }),
        table([new TableRow({ height: { value: 8200, rule: 'atLeast' }, children: [cell(k, { fill: BLACK, ml: 500, mr: 500, mt: 700, mb: 500 })] })], [W]), gap(200)];
    }
    case 'fecho': return [
      new Paragraph({ pageBreakBefore: true, spacing: { after: 200 }, children: [imgRun(b.img, 600, 400)] }),
      ...box([new Paragraph({ children: [new TextRun({ text: b.text, font: HEAD, size: 36, bold: true, color: 'FFFFFF' })] })], { fill: BLACK, mt: 400, mb: 400, ml: 400 }),
      new Paragraph({ children: [new TextRun({ text: 'Imagem ilustrativa gerada por IA', font: HEAD, size: 14, color: GRAY })] })];
    default: return [];
  }
}

// ---------- front matter ----------
const front = [];
front.push(new Paragraph({ children: [new ImageRun({ type: 'png', data: fs.readFileSync('img/logo_insper.png'), transformation: { width: 260, height: 78 }, altText: { title: 'Insper', description: 'Logotipo do Insper', name: 'logo' } })], spacing: { after: 240 } }));
front.push(new Paragraph({ spacing: { after: 160 }, children: [imgRun({ src: 'img/01_capa_aerea_sp.jpg', w: 1024, h: 1536 }, 380, 400)], alignment: AlignmentType.CENTER }));
front.push(new Paragraph({ spacing: { after: 60 }, children: [new TextRun({ text: 'CIDADES & LONGEVIDADE', font: HEAD, size: 18, bold: true, color: RED, characterSpacing: 60 })] }));
front.push(new Paragraph({ spacing: { after: 100 }, children: [new TextRun({ text: 'Hub Cidades & Longevidade', font: HEAD, size: 64, bold: true })] }));
front.push(new Paragraph({ spacing: { after: 300 }, children: [new TextRun({ text: 'Da construção coletiva à agenda de pesquisa aplicada', font: BODY, size: 30, italics: true })] }));
front.push(new Paragraph({ children: [new TextRun({ text: 'Realização: Centro de Estudos das Cidades | Insper', font: HEAD, size: 18, color: GRAY })] }));
front.push(new Paragraph({ children: [new TextRun({ text: 'Imagem da capa: ilustração gerada por IA. [Apoio institucional: logos a definir]', font: HEAD, size: 14, color: GRAY, shading: { type: ShadingType.CLEAR, fill: 'FFFF00', color: 'auto' } })] }));

// créditos
const cred = [new Paragraph({ pageBreakBefore: true, spacing: { after: 240 }, children: [new TextRun({ text: 'HUB CIDADES & LONGEVIDADE', font: HEAD, size: 18, bold: true, color: RED, characterSpacing: 60 })] })];
doc.credits.forEach(g => {
  cred.push(new Paragraph({ spacing: { before: 200, after: 60 }, border: { top: { style: BorderStyle.SINGLE, size: 4, color: 'E2E2E2', space: 6 } }, children: [new TextRun({ text: g.label.toUpperCase(), font: HEAD, size: 15, bold: true, color: RED, characterSpacing: 30 })] }));
  g.items.forEach(it => {
    if (it.b) cred.push(new Paragraph({ spacing: { after: 0 }, children: [new TextRun({ text: it.b, font: HEAD, size: 22, bold: true })] }));
    if (it.s) cred.push(new Paragraph({ spacing: { after: 80 }, children: [new TextRun({ text: it.s, font: HEAD, size: 18, color: it.b ? GRAY : BLACK })] }));
  });
});

// sumário
const toc = [new Paragraph({ pageBreakBefore: true, spacing: { after: 240 }, children: [new TextRun({ text: 'Sumário', font: HEAD, size: 40, bold: true })] }),
  new TableOfContents('Sumário', { hyperlink: true, headingStyleRange: '1-2' })];

// participantes (seção em duas colunas)
const part = [new Paragraph({ spacing: { after: 200 }, children: [new TextRun({ text: 'Participantes', font: HEAD, size: 40, bold: true })] })];
doc.participants.forEach(p => {
  part.push(new Paragraph({ spacing: { after: 0 }, keepNext: true, children: [new TextRun({ text: p.n, font: HEAD, size: 18, bold: true, shading: p.mk ? { type: ShadingType.CLEAR, fill: 'FFFF00', color: 'auto' } : undefined })] }));
  part.push(new Paragraph({ spacing: { after: 90 }, children: [new TextRun({ text: p.r, font: HEAD, size: 15, color: GRAY, shading: p.mk ? { type: ShadingType.CLEAR, fill: 'FFFF00', color: 'auto' } : undefined })] }));
});
part.push(new Paragraph({ spacing: { before: 200 }, children: [new TextRun({ text: doc.participants_note, font: HEAD, size: 15, shading: { type: ShadingType.CLEAR, fill: 'FFFF00', color: 'auto' } })] }));

const body = doc.sections.flatMap(block);

const styles = {
  default: { document: { run: { font: BODY, size: 22 } } },
  paragraphStyles: [
    { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: HEAD, size: 44, bold: true, color: BLACK }, paragraph: { spacing: { before: 240, after: 200 }, keepNext: true, outlineLevel: 0 } },
    { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: HEAD, size: 30, bold: true, color: BLACK }, paragraph: { spacing: { before: 320, after: 140 }, keepNext: true, outlineLevel: 1 } },
    { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true, run: { font: HEAD, size: 24, bold: true, color: RED }, paragraph: { spacing: { before: 240, after: 100 }, keepNext: true, outlineLevel: 2 } },
  ],
};
const numbering = { config: [
  { reference: 'bul', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•', alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
  { reference: 'chk', levels: [{ level: 0, format: LevelFormat.BULLET, text: '✓', alignment: AlignmentType.LEFT, style: { run: { color: RED, bold: true }, paragraph: { indent: { left: 400, hanging: 300 } } } }] },
  { reference: 'sq', levels: [{ level: 0, format: LevelFormat.BULLET, text: '■', alignment: AlignmentType.LEFT, style: { run: { color: RED }, paragraph: { indent: { left: 400, hanging: 300 } } } }] },
] };

const page = { size: { width: 11906, height: 16838 }, margin: { top: 1300, bottom: 1250, left: 1247, right: 1247 } };
const header = new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT, children: [new TextRun({ text: 'HUB CIDADES & LONGEVIDADE', font: HEAD, size: 14, color: GRAY, characterSpacing: 40 })] })] });
const footer = new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER, children: [new TextRun({ children: [PageNumber.CURRENT], font: HEAD, size: 16, bold: true, color: RED })] })] });
const empty = { default: new Header({ children: [new Paragraph({ children: [] })] }) };

const document = new Document({
  creator: 'Insper', title: 'Hub Cidades & Longevidade', description: 'Da construção coletiva à agenda de pesquisa aplicada',
  features: { updateFields: true }, styles, numbering,
  sections: [
    { properties: { page, titlePage: true }, headers: { default: header, first: empty.default }, footers: { default: footer, first: new Footer({ children: [new Paragraph({ children: [] })] }) }, children: [...front, ...cred, ...toc] },
    { properties: { page, type: SectionType.NEXT_PAGE, column: { count: 2, space: 500 } }, headers: { default: header }, footers: { default: footer }, children: part },
    { properties: { page, type: SectionType.NEXT_PAGE }, headers: { default: header }, footers: { default: footer }, children: body },
  ],
});
Packer.toBuffer(document).then(b => { fs.writeFileSync('Hub_Cidades_Longevidade_versao_Word.docx', b); console.log('docx ok', b.length); });
