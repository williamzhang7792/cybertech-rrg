const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, TabStopPosition, TabStopType,
  BorderStyle, AlignmentType, WidthType, ShadingType,
} = require("docx");

const FONT = "Arial";
const PT = 2;
const BODY = 11 * PT;
const H1 = 16 * PT;
const H2 = 14 * PT;
const H3 = 12 * PT;
const H4 = 11 * PT;
const SMALL = 10 * PT;
const BLACK = "000000";
const GRAY = "666666";
const ORANGE = "C65102";
const SP = { line: 240 };

function runs(text) {
  const result = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|\[(?:OPEN|modified|Source)[^\]]*\])/g;
  let last = 0, m;
  while ((m = re.exec(text)) !== null) {
    if (m.index > last) {
      result.push(new TextRun({ text: text.slice(last, m.index), font: FONT, size: BODY, color: BLACK }));
    }
    const tok = m[0];
    if (tok.startsWith("**")) {
      result.push(new TextRun({ text: tok.slice(2, -2), font: FONT, size: BODY, color: BLACK, bold: true }));
    } else if (tok.startsWith("*") && !tok.startsWith("**")) {
      result.push(new TextRun({ text: tok.slice(1, -1), font: FONT, size: BODY, color: BLACK, italics: true }));
    } else if (tok.startsWith("[OPEN")) {
      result.push(new TextRun({ text: tok, font: FONT, size: SMALL, color: ORANGE, italics: true }));
    } else {
      result.push(new TextRun({ text: tok, font: FONT, size: SMALL, color: GRAY, italics: true }));
    }
    last = m.index + tok.length;
  }
  if (last < text.length) {
    result.push(new TextRun({ text: text.slice(last), font: FONT, size: BODY, color: BLACK }));
  }
  if (result.length === 0) {
    result.push(new TextRun({ text: "", font: FONT, size: BODY, color: BLACK }));
  }
  return result;
}

function convert(md) {
  const lines = md.split("\n");
  const els = [];
  let i = 0;

  while (i < lines.length) {
    const t = lines[i].trim();

    if (t === "" || t === "---") { i++; continue; }

    if (t.startsWith("# ")) {
      els.push(new Paragraph({
        spacing: { ...SP, after: 60 },
        alignment: AlignmentType.CENTER,
        children: [new TextRun({ text: t.slice(2), font: FONT, size: H1, bold: true, color: BLACK })],
      }));
      i++; continue;
    }

    if (t.startsWith("## ")) {
      els.push(new Paragraph({
        spacing: { ...SP, before: 300, after: 100 },
        children: [new TextRun({ text: t.slice(3), font: FONT, size: H2, bold: true, color: BLACK })],
      }));
      i++; continue;
    }

    if (t.startsWith("### ")) {
      els.push(new Paragraph({
        spacing: { ...SP, before: 240, after: 100 },
        children: [new TextRun({ text: t.slice(4), font: FONT, size: H3, bold: true, color: BLACK })],
      }));
      i++; continue;
    }

    if (t.startsWith("#### ")) {
      els.push(new Paragraph({
        spacing: { ...SP, before: 200, after: 80 },
        children: [new TextRun({ text: t.slice(5), font: FONT, size: H4, bold: true, color: BLACK, italics: true })],
      }));
      i++; continue;
    }

    if (t.startsWith("> ")) {
      els.push(new Paragraph({
        spacing: { ...SP, after: 120 },
        indent: { left: 720, right: 720 },
        children: runs(t.slice(2)),
      }));
      i++; continue;
    }

    if (t.startsWith("|")) {
      const tableLines = [];
      while (i < lines.length && lines[i].trim().startsWith("|")) {
        tableLines.push(lines[i].trim());
        i++;
      }
      const dataRows = tableLines.filter(l => {
        const cells = l.split("|").filter((_, idx, arr) => idx > 0 && idx < arr.length - 1);
        return !cells.every(c => /^[\s:-]+$/.test(c));
      });
      if (dataRows.length > 0) {
        const parsed = dataRows.map(row =>
          row.split("|").filter((_, idx, arr) => idx > 0 && idx < arr.length - 1).map(c => c.trim())
        );
        parsed.forEach((cells, ri) => {
          const text = cells.join("\t");
          els.push(new Paragraph({
            spacing: { ...SP, after: ri === parsed.length - 1 ? 120 : 40 },
            children: [new TextRun({
              text,
              font: FONT,
              size: SMALL,
              color: BLACK,
              bold: ri === 0,
            })],
          }));
        });
      }
      continue;
    }

    if (t.startsWith("- ")) {
      els.push(new Paragraph({
        spacing: { ...SP, after: 60 },
        indent: { left: 360 },
        children: [
          new TextRun({ text: "\u2022 ", font: FONT, size: BODY, color: BLACK }),
          ...runs(t.slice(2)),
        ],
      }));
      i++; continue;
    }

    const numMatch = t.match(/^(\d+)\.\s(.*)$/);
    if (numMatch) {
      els.push(new Paragraph({
        spacing: { ...SP, after: 80 },
        indent: { left: 360 },
        children: [
          new TextRun({ text: numMatch[1] + ". ", font: FONT, size: BODY, color: BLACK }),
          ...runs(numMatch[2]),
        ],
      }));
      i++; continue;
    }

    const letterMatch = t.match(/^\(([a-z])\)\s(.*)$/);
    if (letterMatch) {
      els.push(new Paragraph({
        spacing: { ...SP, after: 80 },
        indent: { left: 360 },
        children: [
          new TextRun({ text: `(${letterMatch[1]}) `, font: FONT, size: BODY, color: BLACK }),
          ...runs(letterMatch[2]),
        ],
      }));
      i++; continue;
    }

    els.push(new Paragraph({
      spacing: { ...SP, after: 120 },
      children: runs(t),
    }));
    i++;
  }

  return els;
}

async function main() {
  const args = process.argv.slice(2);
  if (args.length < 2) {
    console.error("Usage: node md_to_docx.js <input.md> <output.docx>");
    process.exit(1);
  }
  const mdPath = path.resolve(args[0]);
  const outPath = path.resolve(args[1]);

  const md = fs.readFileSync(mdPath, "utf-8");
  const children = convert(md);

  const doc = new Document({
    background: { color: "FFFFFF" },
    sections: [{
      properties: {
        page: {
          size: { width: 12240, height: 15840 },
          margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 },
        },
      },
      children,
    }],
  });

  const buffer = await Packer.toBuffer(doc);
  const outDir = path.dirname(outPath);
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });
  fs.writeFileSync(outPath, buffer);
  console.log(`Written to ${outPath} (${buffer.length} bytes)`);
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
