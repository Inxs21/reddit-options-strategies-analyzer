const {
  Document, Packer, Paragraph, TextRun, AlignmentType,
  HeadingLevel, LevelFormat, PageNumber, Header, Footer,
  BorderStyle, ShadingType, Table, TableRow, TableCell,
  WidthType, VerticalAlign
} = require("docx");
const fs = require("fs");

const BLUE = "1F4E79";
const LIGHT_BLUE = "D6E4F0";
const DARK = "1A1A1A";
const GRAY = "555555";

function heading1(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_1,
    spacing: { before: 360, after: 120 },
    border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "2E75B6", space: 4 } },
    children: [new TextRun({ text, bold: true, size: 30, color: BLUE, font: "Arial" })]
  });
}

function heading2(text) {
  return new Paragraph({
    heading: HeadingLevel.HEADING_2,
    spacing: { before: 240, after: 80 },
    children: [new TextRun({ text, bold: true, size: 24, color: BLUE, font: "Arial" })]
  });
}

function body(text, opts = {}) {
  return new Paragraph({
    spacing: { before: 80, after: 80 },
    alignment: opts.justify ? AlignmentType.JUSTIFIED : AlignmentType.LEFT,
    children: [new TextRun({ text, size: 22, color: DARK, font: "Arial", ...opts })]
  });
}

function bullet(text, bold_prefix = null) {
  const children = [];
  if (bold_prefix) {
    children.push(new TextRun({ text: bold_prefix + " ", bold: true, size: 22, font: "Arial", color: DARK }));
    children.push(new TextRun({ text, size: 22, font: "Arial", color: DARK }));
  } else {
    children.push(new TextRun({ text, size: 22, font: "Arial", color: DARK }));
  }
  return new Paragraph({
    numbering: { reference: "bullets", level: 0 },
    spacing: { before: 60, after: 60 },
    children
  });
}

function spacer(lines = 1) {
  return new Paragraph({ children: [new TextRun({ text: "", size: 22 })], spacing: { before: 80 * lines, after: 0 } });
}

function callout(label, text) {
  const border = { style: BorderStyle.SINGLE, size: 1, color: "2E75B6" };
  return new Table({
    width: { size: 9360, type: WidthType.DXA },
    columnWidths: [9360],
    rows: [
      new TableRow({
        children: [
          new TableCell({
            borders: { top: border, bottom: border, left: border, right: border },
            shading: { fill: "EBF3FB", type: ShadingType.CLEAR },
            margins: { top: 120, bottom: 120, left: 180, right: 180 },
            width: { size: 9360, type: WidthType.DXA },
            children: [
              new Paragraph({
                spacing: { before: 0, after: 60 },
                children: [new TextRun({ text: label, bold: true, size: 22, color: BLUE, font: "Arial" })]
              }),
              new Paragraph({
                spacing: { before: 0, after: 0 },
                children: [new TextRun({ text, size: 22, color: DARK, font: "Arial" })]
              })
            ]
          })
        ]
      })
    ]
  });
}

const doc = new Document({
  numbering: {
    config: [
      {
        reference: "bullets",
        levels: [{
          level: 0, format: LevelFormat.BULLET, text: "-",
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 540, hanging: 360 } } }
        }]
      }
    ]
  },
  styles: {
    default: {
      document: { run: { font: "Arial", size: 22, color: DARK } }
    },
    paragraphStyles: [
      {
        id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 30, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 360, after: 120 }, outlineLevel: 0 }
      },
      {
        id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: "Arial", color: BLUE },
        paragraph: { spacing: { before: 240, after: 80 }, outlineLevel: 1 }
      }
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1080, right: 1260, bottom: 1080, left: 1260 }
      }
    },
    headers: {
      default: new Header({
        children: [
          new Paragraph({
            border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "2E75B6", space: 4 } },
            children: [
              new TextRun({ text: "Project Writeup  |  Reddit Options Strategy Analyzer", size: 18, color: GRAY, font: "Arial" })
            ]
          })
        ]
      })
    },
    footers: {
      default: new Footer({
        children: [
          new Paragraph({
            alignment: AlignmentType.RIGHT,
            border: { top: { style: BorderStyle.SINGLE, size: 4, color: "2E75B6", space: 4 } },
            children: [
              new TextRun({ text: "Page ", size: 18, color: GRAY, font: "Arial" }),
              new TextRun({ children: [PageNumber.CURRENT], size: 18, color: GRAY, font: "Arial" }),
              new TextRun({ text: " of ", size: 18, color: GRAY, font: "Arial" }),
              new TextRun({ children: [PageNumber.TOTAL_PAGES], size: 18, color: GRAY, font: "Arial" })
            ]
          })
        ]
      })
    },
    children: [

      // ── TITLE BLOCK ──────────────────────────────────────────────────
      new Paragraph({
        spacing: { before: 0, after: 60 },
        children: [new TextRun({ text: "Reddit Options Strategy Analyzer", bold: true, size: 44, color: BLUE, font: "Arial" })]
      }),
      new Paragraph({
        spacing: { before: 0, after: 60 },
        children: [new TextRun({ text: "An end-to-end AI-powered tool to surface, extract, and replicate", size: 24, color: GRAY, font: "Arial", italics: true })]
      }),
      new Paragraph({
        spacing: { before: 0, after: 0 },
        children: [new TextRun({ text: "profitable options strategies from Reddit communities", size: 24, color: GRAY, font: "Arial", italics: true })]
      }),
      spacer(2),

      // ── OVERVIEW ─────────────────────────────────────────────────────
      heading1("Project Overview"),
      body(
        "The Reddit Options Strategy Analyzer is a fully automated intelligence tool designed to continuously scan r/options — " +
        "one of the most active retail options trading communities on the internet — extract structured trading strategies from unstructured " +
        "post text and comment threads, score them by credibility, and present them as actionable replication guides. " +
        "The system removes the manual effort of reading hundreds of posts a day and converts community knowledge into a structured, filterable database of strategies.",
        { justify: true }
      ),
      spacer(),
      callout(
        "Core Goal",
        "Give a retail options trader the ability to identify, evaluate, and replicate profitable strategies shared by the Reddit community — " +
        "in under 30 seconds, with zero manual reading required."
      ),
      spacer(),

      // ── MOTIVATION ───────────────────────────────────────────────────
      heading1("Why I Built This"),
      body(
        "Reddit communities like r/options are a genuine source of alpha — experienced traders regularly post detailed breakdowns of their positions, " +
        "their reasoning, entry and exit points, and actual P&L results. The problem is signal-to-noise: for every useful post there are dozens " +
        "of questions, memes, and loss porn. Manually filtering through this content every day is time-consuming and inconsistent.",
        { justify: true }
      ),
      spacer(),
      body("The motivation came down to three things:", {}),
      bullet("Volume: r/options sees hundreds of posts daily — no individual can process all of it."),
      bullet("Recency: markets change fast; a strategy that worked last week may not work today, so a tool that runs on-demand on fresh data is more useful than a static resource."),
      bullet("Replication gap: most posts describe what happened but not how to replicate it step by step. The tool bridges that gap using AI to synthesize entry rules, exit rules, and capital requirements from raw narrative text."),
      spacer(),

      // ── WHAT I BUILT ─────────────────────────────────────────────────
      heading1("What I Built"),
      body(
        "The system is composed of four independent modules that work together as a pipeline:",
        {}
      ),
      spacer(),

      heading2("1. Reddit Scraper (No API Key Required)"),
      body(
        "Rather than using Reddit's official API — which now requires a formal application process and has been significantly restricted since 2023 — " +
        "the scraper hits Reddit's native public JSON endpoints (e.g. reddit.com/r/options/hot.json). Every public Reddit page exposes a .json " +
        "version of its data, making registration entirely unnecessary. The scraper filters posts using a keyword list covering core options " +
        "vocabulary (spreads, Greeks, expiration dates, strategy names) and discards low-signal content before it ever reaches the AI layer.",
        { justify: true }
      ),
      spacer(),

      heading2("2. Groq AI Analysis Engine"),
      body(
        "Each batch of posts is sent to a large language model via the Groq inference API (free tier, Llama 3.1 8B). The model is given a " +
        "structured system prompt that instructs it to behave as an expert options analyst and return strictly formatted JSON. For every strategy " +
        "found, it extracts: the trade legs (buy/sell, strike, expiration, quantity), entry and exit conditions, max profit and max loss, " +
        "capital required, claimed results from the poster, and a step-by-step replication guide. Posts are batched five at a time to minimize " +
        "API calls and stay within free-tier token limits.",
        { justify: true }
      ),
      spacer(),

      heading2("3. Strategy Compiler & Scorer"),
      body(
        "Raw model outputs are deduplicated, ranked by confidence score, and stored as both JSON (for programmatic use) and CSV (for spreadsheet analysis). " +
        "The confidence scoring logic is embedded in the model prompt: strategies earn a 'high' rating only when they include specific entry/exit rules " +
        "and realistic return claims. Vague posts, extraordinary claims (>100% returns in days), or strategies with no defined risk get rated 'low' automatically.",
        { justify: true }
      ),
      spacer(),

      heading2("4. CLI Interface"),
      body(
        "The entire pipeline is driven from a simple command-line interface with three commands: scan (fetch and analyze hot/top/new posts), " +
        "search (targeted query against r/options), and view (filter and browse previously saved results by confidence, ticker, or strategy type). " +
        "Results are printed as formatted strategy cards in the terminal and saved to disk for later reference.",
        { justify: true }
      ),
      spacer(),

      // ── CHALLENGES ───────────────────────────────────────────────────
      heading1("Challenges"),

      heading2("API Access and Cost Constraints"),
      body(
        "The original design used Anthropic's Claude API for analysis, but the cost model was a blocker for a personal tool. " +
        "The project went through three AI backends before landing on a working free solution:",
        { justify: true }
      ),
      bullet("Anthropic Claude: best quality, but no free tier."),
      bullet("Google Gemini Flash: free tier exists but the API key had a project-level quota of zero — a known issue when keys are created via Google Cloud Console rather than AI Studio."),
      bullet("Groq (Llama 3.1): free tier with 200k tokens/day. Required restructuring the prompt to be more concise and batching posts to stay within per-minute token limits."),
      body(
        "This forced a useful architectural discipline: the analyzer module was written with a clean interface so the underlying model could be swapped " +
        "without touching the scraper or compiler layers.",
        { justify: true }
      ),
      spacer(),

      heading2("Reddit API Restrictions"),
      body(
        "Reddit's official API has been progressively locked down since mid-2023. Setting up a script application through their developer portal " +
        "requires accepting new terms and completing a registration flow that was not designed for simple personal scripts. " +
        "The solution was to bypass the official API entirely and use Reddit's undocumented-but-stable JSON endpoints. " +
        "Any public Reddit URL can be suffixed with .json to return the raw post data — no OAuth, no registration, no API key. " +
        "This also removed the PRAW dependency, simplifying the stack to pure requests calls.",
        { justify: true }
      ),
      spacer(),

      heading2("Rate Limiting and Throughput"),
      body(
        "The initial design made one AI API call per post. With 25 posts, that meant 25 sequential API calls — slow and expensive in token terms. " +
        "The first runs hit Groq's per-minute token limit (6,000 TPM for the 70B model) within 18 posts and crashed. Two fixes resolved this:",
        { justify: true }
      ),
      bullet("Switched from llama-3.3-70b (100k tokens/day) to llama-3.1-8b-instant (200k tokens/day)."),
      bullet("Batched 5 posts per API call, reducing call count from 25 to 3 — a 5x reduction in API overhead and total runtime."),
      body("The full scan now completes in under 30 seconds for 15 posts.", {}),
      spacer(),

      heading2("Windows Terminal Encoding"),
      body(
        "Reddit post titles frequently contain emoji (e.g. prayer hands, rocket ships, chart emojis). The Windows console defaults to cp1252 encoding, " +
        "which cannot render most Unicode characters. This caused the tool to crash mid-analysis when a post title containing an emoji was printed to the terminal. " +
        "The fix was a single sanitization pass on any string before it touched stdout — encoding to ASCII and ignoring unmappable characters. " +
        "This also required removing the Rich terminal library entirely, which used Unicode box-drawing characters and spinners that triggered the same crash.",
        { justify: true }
      ),
      spacer(),

      // ── IMPACT ───────────────────────────────────────────────────────
      heading1("Impact & Results"),
      body(
        "The tool is fully operational and produces structured, actionable output on every run. A representative scan of r/options hot posts yields:",
        {}
      ),
      spacer(),
      callout(
        "Sample Output from a Single Scan",
        "15 posts analyzed in ~25 seconds. 10 unique strategies extracted. 4 rated HIGH confidence. " +
        "Strategies included: Covered Call (NVDA, +10-12%/yr), Iron Condor (SPX, 18.3% backtested), " +
        "Covered Short Strangle (HOOD/RDDT, +40%), Short Puts. " +
        "All saved as JSON + CSV for later filtering."
      ),
      spacer(),
      body("Beyond the raw output, the project demonstrated several broader capabilities:", {}),
      bullet("Full pipeline from raw web data to structured intelligence with zero paid subscriptions."),
      bullet("On-demand analysis means the data is always current — unlike static strategy guides or YouTube tutorials."),
      bullet("The CSV output feeds directly into a spreadsheet for filtering by confidence, ticker, or strategy type, enabling quick comparison across dozens of strategies."),
      bullet("The search command enables targeted research — e.g. 'iron condor earnings' or 'wheel strategy TSLA' — making it useful beyond passive scanning."),
      spacer(),

      // ── LEARNINGS ────────────────────────────────────────────────────
      heading1("Key Learnings"),

      heading2("Free Tiers Have Real Constraints — Design Around Them"),
      body(
        "Every free AI API has a token budget, not just a request budget. Designing prompts to be information-dense but concise, " +
        "and batching inputs, is essential for staying within free-tier limits without sacrificing quality. " +
        "The 5-posts-per-call batch approach reduced token overhead by roughly 40% compared to individual calls because the system prompt was only sent once per batch.",
        { justify: true }
      ),
      spacer(),

      heading2("Official APIs Are Not Always the Right Tool"),
      body(
        "Reddit's official API would have provided cleaner data and more features (comment trees, user history), " +
        "but the registration friction and rate limits made it impractical for a personal tool. " +
        "The public JSON endpoints provided 90% of the needed data with zero friction. " +
        "Understanding what a platform exposes publicly vs. what requires authentication is a useful skill that applies broadly.",
        { justify: true }
      ),
      spacer(),

      heading2("Prompt Engineering for Structured Output"),
      body(
        "Getting a language model to reliably return structured JSON from unstructured Reddit posts required careful prompt design. " +
        "Key techniques that improved reliability: defining the exact JSON schema in the prompt, using response_format: json_object to enforce JSON output at the API level, " +
        "embedding confidence-scoring rules directly in the prompt rather than post-processing, and including a post_id field in the schema so strategies could be matched back to their source posts in batch calls.",
        { justify: true }
      ),
      spacer(),

      heading2("The Importance of Output Portability"),
      body(
        "Saving results as both JSON and CSV was a small decision with outsized value. " +
        "JSON enables programmatic filtering and future automation (e.g. alerting when a high-confidence strategy is found). " +
        "CSV lets non-technical users — or just a different version of yourself — open and sort the data in Excel without writing any code. " +
        "Building output portability in from the start is almost always worth the extra ten minutes.",
        { justify: true }
      ),
      spacer(),
      spacer(),

      // ── CLOSING ──────────────────────────────────────────────────────
      new Paragraph({
        spacing: { before: 120, after: 0 },
        border: { top: { style: BorderStyle.SINGLE, size: 2, color: "CCCCCC", space: 6 } },
        children: [
          new TextRun({
            text: "The project is live, runs end-to-end in under 30 seconds, and costs $0 to operate. " +
                  "It is a direct application of the principle that most data problems can be solved with public APIs, open-source models, and careful prompt design — without spending money on infrastructure.",
            size: 20, color: GRAY, font: "Arial", italics: true
          })
        ]
      })
    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync("Reddit_Options_Strategy_Analyzer_Writeup.docx", buffer);
  console.log("Done: Reddit_Options_Strategy_Analyzer_Writeup.docx");
});
