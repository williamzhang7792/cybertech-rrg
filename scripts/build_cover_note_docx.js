const fs = require("fs");
const path = require("path");
const {
  Document,
  Packer,
  Paragraph,
  TextRun,
  Table,
  TableRow,
  TableCell,
  BorderStyle,
  AlignmentType,
  WidthType,
  ShadingType,
  TableLayoutType,
} = require("docx");

const FONT = "Arial";
const BODY_SIZE = 22;       // 11pt in half-points
const HEADER_SIZE = 28;     // 14pt
const SUBHEADER_SIZE = 24;  // 12pt
const TEXT_COLOR = "000000";
const BORDER_COLOR = "CCCCCC";
const HEADER_FILL = "D5E8F0";
const SINGLE_SPACING = { line: 240 };
const AFTER_PARA = { after: 120 };

const thinBorder = {
  style: BorderStyle.SINGLE,
  size: 1,
  color: BORDER_COLOR,
};

const tableBorders = {
  top: thinBorder,
  bottom: thinBorder,
  left: thinBorder,
  right: thinBorder,
  insideHorizontal: thinBorder,
  insideVertical: thinBorder,
};

function bodyText(text) {
  return new Paragraph({
    spacing: { ...SINGLE_SPACING, ...AFTER_PARA },
    children: [new TextRun({ text, font: FONT, size: BODY_SIZE, color: TEXT_COLOR })],
  });
}

function sectionHeader(text) {
  return new Paragraph({
    spacing: { ...SINGLE_SPACING, before: 240, after: 120 },
    children: [new TextRun({ text, font: FONT, size: HEADER_SIZE, bold: true, color: TEXT_COLOR })],
  });
}

function gapItem(number, boldPart, rest) {
  return new Paragraph({
    spacing: { ...SINGLE_SPACING, ...AFTER_PARA },
    children: [
      new TextRun({ text: `${number}. `, font: FONT, size: BODY_SIZE, color: TEXT_COLOR }),
      new TextRun({ text: boldPart, font: FONT, size: BODY_SIZE, bold: true, color: TEXT_COLOR }),
      new TextRun({ text: ` ${rest}`, font: FONT, size: BODY_SIZE, color: TEXT_COLOR }),
    ],
  });
}

function tableHeaderCell(text, width) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    shading: { type: ShadingType.CLEAR, fill: HEADER_FILL },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [
      new Paragraph({
        spacing: SINGLE_SPACING,
        children: [new TextRun({ text, font: FONT, size: BODY_SIZE, bold: true, color: TEXT_COLOR })],
      }),
    ],
  });
}

function tableBodyCell(text, width) {
  return new TableCell({
    width: { size: width, type: WidthType.DXA },
    margins: { top: 80, bottom: 80, left: 120, right: 120 },
    children: [
      new Paragraph({
        spacing: SINGLE_SPACING,
        children: [new TextRun({ text, font: FONT, size: BODY_SIZE, color: TEXT_COLOR })],
      }),
    ],
  });
}

const assumptions = [
  ["Claim frequency", "2.0%-5.0% by risk tier"],
  ["Average severity", "$120K-$250K by risk tier"],
  ["Loss costs", "LEV-based at $100K basic limit"],
  ["Blended avg premium", "$6,003/member"],
  ["All-in load", "20% UW + 10% mgmt fee + 5% reinsurance + 5% DCCE = 40%"],
  ["Permissible loss ratio", "60%"],
  ["Actual loss ratio", "30%-34% (Year 1-5)"],
  ["Initial capital", "$1,000,000"],
  ["Members", "30 (Year 1) to 175 (Year 5)"],
  ["Domicile", "Georgia"],
];

const COL1 = 3200;
const COL2 = 6160;

const assumptionsTable = new Table({
  layout: TableLayoutType.FIXED,
  width: { size: COL1 + COL2, type: WidthType.DXA },
  borders: tableBorders,
  rows: [
    new TableRow({
      children: [
        tableHeaderCell("Assumption", COL1),
        tableHeaderCell("Value", COL2),
      ],
    }),
    ...assumptions.map(
      ([a, v]) =>
        new TableRow({
          children: [tableBodyCell(a, COL1), tableBodyCell(v, COL2)],
        })
    ),
  ],
});

const gaps = [
  ["No proprietary claims data.", "All loss assumptions from public benchmarks. Corgi's data would enable calibration to actual tech company experience."],
  ["Loss ratio methodology.", "Basic-limit losses against blended-limit premiums embeds ~30% vs 60% conservatism. Limit-blended approach is a Year 2 refinement."],
  ["Actuarial opinion unsigned.", "Requires FCAS/ACAS + MAAA signature before submission."],
  ["Reinsurance terms indicative.", "XoL parameters are estimates. Final terms require broker placement. Aggregate excess recommended but not yet structured."],
  ["State exception pages not developed.", "Each operating state may require additional disclosures beyond the mandatory RRG notice."],
  ["Monte Carlo limitations.", "Simulation uses uncapped severities without policy limits or reinsurance recoveries. Results are a conservative upper bound."],
];

const doc = new Document({
  background: { color: "FFFFFF" },
  sections: [
    {
      properties: {
        page: {
          size: { width: 12240, height: 15840 },
          margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 },
        },
      },
      children: [
        // Title
        new Paragraph({
          spacing: { ...SINGLE_SPACING, after: 60 },
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({
              text: "CYBERTECH RRG: COVER NOTE",
              font: FONT,
              size: HEADER_SIZE,
              bold: true,
              color: TEXT_COLOR,
            }),
          ],
        }),

        // Prepared by
        new Paragraph({
          spacing: { ...SINGLE_SPACING, after: 200 },
          alignment: AlignmentType.CENTER,
          children: [
            new TextRun({
              text: "Prepared by: William Zhang | April 2026",
              font: FONT,
              size: BODY_SIZE,
              color: TEXT_COLOR,
            }),
          ],
        }),

        // Purpose
        sectionHeader("Purpose"),
        bodyText(
          "Draft regulatory filing and go-to-market strategy for CyberTech RRG, a proposed Risk Retention Group writing Cyber Liability insurance for US technology companies. Domiciled in Georgia, managed by Corgi."
        ),

        // Source Code
        sectionHeader("Source Code"),
        bodyText(
          "All models generated via Python/openpyxl. GitHub repo: github.com/[username]/cybertech-rrg. Change config.py, re-run main.py, all workbooks regenerate."
        ),
        bodyText(
          "See docs/Glossary.md for definitions of technical terms used throughout this package."
        ),

        // Reading Order
        sectionHeader("Reading Order"),
        bodyText(
          "Cover Note \u2192 Reasoning \u2192 Underwriting Guidelines \u2192 Base Rates \u2192 Policy Forms \u2192 Feasibility Study \u2192 GTM Presentation \u2192 Financial Model"
        ),

        // Key Assumptions
        sectionHeader("Key Assumptions"),
        assumptionsTable,
        new Paragraph({
          spacing: { ...SINGLE_SPACING, before: 120, after: 120 },
          children: [
            new TextRun({
              text: "Loss ratio of ~30% reflects basic-limit loss projection against blended-limit premiums; a fully limit-blended approach produces ~60%. See Pro Forma Technical Note in 04_Feasibility_Study_v1.xlsx.",
              font: FONT,
              size: BODY_SIZE,
              italics: true,
              color: TEXT_COLOR,
            }),
          ],
        }),

        // Material Gaps
        sectionHeader("Material Gaps"),
        ...gaps.map(([bold, rest], i) => gapItem(i + 1, bold, rest)),
      ],
    },
  ],
});

async function main() {
  const buffer = await Packer.toBuffer(doc);
  const outDir = path.join(__dirname, "..", "Cyber_RRG_Filing_WilliamZhang");
  if (!fs.existsSync(outDir)) fs.mkdirSync(outDir, { recursive: true });
  const outPath = path.join(outDir, "00_Cover_Note.docx");
  fs.writeFileSync(outPath, buffer);
  console.log(`Written to ${outPath} (${buffer.length} bytes)`);
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
