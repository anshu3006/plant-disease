// Shared docx helpers for the Software Engineering report (same look as the Phase-II report).
const fs = require("fs");
const path = require("path");
const {
  AlignmentType, BorderStyle, Footer, Header, HeadingLevel, ImageRun, LevelFormat, PageBorderDisplay,
  PageBorderOffsetFrom, PageNumber, Paragraph, PositionalTab, PositionalTabAlignment, PositionalTabLeader,
  PositionalTabRelativeTo, ShadingType, Table, TableCell, TableLayoutType, TableRow, TextRun, VerticalAlign, WidthType,
} = require("docx");

const FONT = "Times New Roman";
const TEXT_W = 9026;
const state = { chapter: 0, fig: 0, tab: 0, figures: [], tables: [], numList: 0 };

const run = (text, o = {}) => new TextRun({ text, font: FONT, size: o.size || 24, bold: o.bold, italics: o.italics, color: o.color });

function rich(text, o = {}) {
  return String(text).split(/(\*\*[^*]+\*\*|`[^`]+`)/).filter(Boolean).map((t) => {
    if (t.startsWith("**")) return run(t.slice(2, -2), { ...o, bold: true });
    if (t.startsWith("`")) return new TextRun({ text: t.slice(1, -1), font: "Consolas", size: (o.size || 24) - 3 });
    return run(t, o);
  });
}

const P = (text, o = {}) => new Paragraph({
  children: rich(text, o.run), alignment: o.align || AlignmentType.JUSTIFIED,
  spacing: { line: o.line || 360, after: o.after ?? 120, before: o.before || 0 }, keepNext: o.keepNext, indent: o.indent,
});

function H1(text, o = {}) {
  state.chapter += 1; state.fig = 0; state.tab = 0;
  // the first chapter already starts on a new page (section break), so no extra page break there
  return new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: !o.first, children: [run(`Chapter ${state.chapter}: ${text}`)] });
}
const H1plain = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, pageBreakBefore: true, children: [run(text)] });
const H2 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(text)] });
const H3 = (text, o = {}) => new Paragraph({ heading: HeadingLevel.HEADING_3, pageBreakBefore: o.pageBreak, children: [run(text)] });

const bullets = (items) => items.map((t) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, children: rich(t), alignment: AlignmentType.JUSTIFIED, spacing: { line: 320, after: 60 } }));
const numbered = (items) => {
  const ref = `num${state.numList++ % 60}`;
  return items.map((t) => new Paragraph({ numbering: { reference: ref, level: 0 }, children: rich(t), alignment: AlignmentType.JUSTIFIED, spacing: { line: 320, after: 60 } }));
};

function pngSize(file) {
  const b = fs.readFileSync(file);
  return { w: b.readUInt32BE(16), h: b.readUInt32BE(20), data: b };
}

/** Auto-numbered figure ("Figure <chapter>.<n>: title"). */
function figure(file, title, widthIn = 6.0, maxHeightIn = 8.6) {
  const { w, h, data } = pngSize(file);
  let width = widthIn * 96, height = (width * h) / w;
  if (height > maxHeightIn * 96) { height = maxHeightIn * 96; width = (height * w) / h; }
  state.fig += 1;
  const caption = `Figure ${state.chapter}.${state.fig}: ${title}`;
  state.figures.push(caption);
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true, spacing: { before: 120, after: 60 },
      children: [new ImageRun({ type: "png", data, transformation: { width: Math.round(width), height: Math.round(height) } })] }),
    new Paragraph({ style: "FigCaption", children: [run(caption, { size: 22, bold: true })] }),
  ];
}

const grey = { style: BorderStyle.SINGLE, size: 4, color: "808080" };
const cellBorders = { top: grey, bottom: grey, left: grey, right: grey };

/** Auto-numbered table. rows: arrays of strings (use \n for line breaks, **bold**). o: {size, align[], keep, shade(rowIndex)} */
function table(title, headers, rows, widths, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const w = widths.map((x) => Math.round((x * TEXT_W) / total));
  w[w.length - 1] += TEXT_W - w.reduce((a, b) => a + b, 0);
  const fsz = o.size || 20;
  const cell = (text, i, head, ri, last) => new TableCell({
    width: { size: w[i], type: WidthType.DXA }, borders: cellBorders,
    shading: head ? { type: ShadingType.CLEAR, fill: "D9E2F3", color: "auto" }
      : (o.shade && o.shade(ri, i) ? { type: ShadingType.CLEAR, fill: o.shade(ri, i), color: "auto" } : undefined),
    margins: { top: 50, bottom: 50, left: 90, right: 90 }, verticalAlign: VerticalAlign.CENTER,
    children: String(text ?? "").split("\n").map((line) => new Paragraph({
      alignment: o.align?.[i] || AlignmentType.LEFT, keepNext: o.keep && !last, spacing: { line: 250, after: 0 },
      children: rich(line, { size: fsz, bold: head || undefined }) })),
  });
  const out = [];
  if (title) {
    state.tab += 1;
    const caption = `Table ${state.chapter}.${state.tab}: ${title}`;
    state.tables.push(caption);
    out.push(new Paragraph({ style: "TabCaption", keepNext: true, children: [run(caption, { size: 22, bold: true })] }));
  }
  out.push(new Table({
    width: { size: TEXT_W, type: WidthType.DXA }, columnWidths: w, layout: TableLayoutType.FIXED,
    rows: [
      ...(headers ? [new TableRow({ tableHeader: true, cantSplit: true, children: headers.map((t, i) => cell(t, i, true, -1, false)) })] : []),
      ...rows.map((r, ri) => new TableRow({ cantSplit: true, children: r.map((t, i) => cell(t, i, false, ri, ri === rows.length - 1)) })),
    ],
  }));
  out.push(new Paragraph({ spacing: { after: 120 }, children: [] }));
  return out;
}

const centered = (text, o = {}) => new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: o.after ?? 0, line: o.line || 240, before: o.before || 0 }, children: [run(text, o)] });

const pageBorders = {
  pageBorders: { display: PageBorderDisplay.ALL_PAGES, offsetFrom: PageBorderOffsetFrom.PAGE },
  pageBorderTop: { style: BorderStyle.THIN_THICK_SMALL_GAP, size: 24, color: "auto", space: 24 },
  pageBorderLeft: { style: BorderStyle.THIN_THICK_SMALL_GAP, size: 24, color: "auto", space: 24 },
  pageBorderBottom: { style: BorderStyle.THICK_THIN_SMALL_GAP, size: 24, color: "auto", space: 24 },
  pageBorderRight: { style: BorderStyle.THICK_THIN_SMALL_GAP, size: 24, color: "auto", space: 24 },
};
const page = (numberFormat) => ({
  size: { width: 11906, height: 16838 },
  margin: { top: 1440, right: 1440, bottom: 1440, left: 1440, header: 708, footer: 708 },
  borders: pageBorders,
  pageNumbers: numberFormat ? { start: 1, formatType: numberFormat } : undefined,
});
const footer = (withDept) => new Footer({ children: [new Paragraph({
  alignment: withDept ? AlignmentType.LEFT : AlignmentType.CENTER,
  children: [
    ...(withDept ? [run("Dept. of CSE, SIT, Tumakuru", { size: 20 })] : []),
    new TextRun({ children: [new PositionalTab({ alignment: PositionalTabAlignment.RIGHT, relativeTo: PositionalTabRelativeTo.MARGIN, leader: PositionalTabLeader.NONE })] }),
    new TextRun({ children: [PageNumber.CURRENT], font: FONT, size: 20 }),
  ] })] });
const header = (text) => new Header({ children: [new Paragraph({ alignment: AlignmentType.RIGHT,
  border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "808080", space: 2 } },
  children: [run(text, { size: 18, italics: true })] })] });

const numberingConfig = [
  { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ...Array.from({ length: 60 }, (_, i) => ({ reference: `num${i}`, levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] })),
];

const styles = {
  default: { document: { run: { font: FONT, size: 24 } } },
  paragraphStyles: [
    { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 32, bold: true, color: "000000" }, paragraph: { alignment: AlignmentType.CENTER, spacing: { after: 360 }, outlineLevel: 0 } },
    { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 28, bold: true, color: "000000" }, paragraph: { spacing: { before: 280, after: 140 }, keepNext: true, outlineLevel: 1 } },
    { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true, run: { font: FONT, size: 24, bold: true, color: "000000" }, paragraph: { spacing: { before: 220, after: 100 }, keepNext: true, outlineLevel: 2 } },
    { id: "FigCaption", name: "FigCaption", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 22, bold: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 60, after: 240 } } },
    { id: "TabCaption", name: "TabCaption", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 22, bold: true }, paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 160, after: 100 }, keepNext: true } },
  ],
};

module.exports = { FONT, TEXT_W, state, run, rich, P, H1, H1plain, H2, H3, bullets, numbered, figure, table, centered, page, footer, header, numberingConfig, styles };
