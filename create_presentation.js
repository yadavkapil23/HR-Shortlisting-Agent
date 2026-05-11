// HR Resume Shortlisting Agent - Presentation Generator
// Using PptxGenJS

const PptxGenJS = require('pptxgenjs');

// Create presentation
const pres = new PptxGenJS();
pres.defineLayout({ name: 'LAYOUT1', master: 'MASTER1' });

// Color Palette (Professional AI/Tech theme)
const colors = {
  primary: '#1E40AF',      // Bold Navy Blue
  secondary: '#3B82F6',    // Light Blue
  accent: '#10B981',       // Emerald Green
  dark: '#1F2937',         // Dark Gray
  light: '#F9FAFB',        // Off-white
  text: '#111827',         // Almost black
  muted: '#6B7280'         // Gray
};

// Set slide defaults
pres.defineLayout({ name: 'BLANK' });
pres.defineLayout({ name: 'TITLE_SLIDE' });

// Helper function for title slides
function addTitleSlide(pres, title, subtitle) {
  const slide = pres.addSlide();
  slide.background = { color: colors.primary };

  slide.addText(title, {
    x: 0.5, y: 2.5, w: 9, h: 1.5,
    fontSize: 54, bold: true, color: '#FFFFFF',
    align: 'left', fontFace: 'Arial'
  });

  slide.addText(subtitle, {
    x: 0.5, y: 4.2, w: 9, h: 1,
    fontSize: 24, color: colors.secondary,
    align: 'left', fontFace: 'Arial'
  });

  // Bottom accent line
  slide.addShape(pres.ShapeType.rect, {
    x: 0, y: 6.8, w: 2, h: 0.08,
    fill: { color: colors.accent },
    line: { type: 'none' }
  });
}

// Helper function for content slides
function addContentSlide(pres, title, content) {
  const slide = pres.addSlide();
  slide.background = { color: colors.light };

  // Title bar
  slide.addShape(pres.ShapeType.rect, {
    x: 0, y: 0, w: 10, h: 0.8,
    fill: { color: colors.primary },
    line: { type: 'none' }
  });

  slide.addText(title, {
    x: 0.5, y: 0.15, w: 9, h: 0.5,
    fontSize: 40, bold: true, color: '#FFFFFF',
    align: 'left', fontFace: 'Arial'
  });

  return slide;
}

// ========== SLIDE 1: TITLE SLIDE ==========
addTitleSlide(
  pres,
  'HR Resume Shortlisting Agent',
  'AI-Powered Candidate Evaluation & Ranking'
);

// ========== SLIDE 2: PROBLEM STATEMENT ==========
{
  const slide = addContentSlide(pres, 'The Problem', null);

  // Problem boxes
  const problems = [
    { icon: '⏱️', title: 'Time Consuming', desc: 'HR teams screen 100s of applications per role' },
    { icon: '😫', title: 'Fatigue & Bias', desc: 'Manual screening leads to inconsistency & unconscious bias' },
    { icon: '📊', title: 'Lack of Standards', desc: 'No consistent evaluation criteria across evaluators' }
  ];

  problems.forEach((p, i) => {
    const x = 0.5 + (i * 3.1);

    // Icon circle
    slide.addShape(pres.ShapeType.ellipse, {
      x: x + 0.8, y: 1.2, w: 0.6, h: 0.6,
      fill: { color: colors.secondary },
      line: { type: 'none' }
    });

    slide.addText(p.icon, {
      x: x + 0.8, y: 1.2, w: 0.6, h: 0.6,
      fontSize: 32, align: 'center', valign: 'middle'
    });

    slide.addText(p.title, {
      x: x, y: 1.95, w: 1.8, h: 0.4,
      fontSize: 16, bold: true, color: colors.text,
      align: 'center', fontFace: 'Arial'
    });

    slide.addText(p.desc, {
      x: x, y: 2.4, w: 1.8, h: 1,
      fontSize: 12, color: colors.muted,
      align: 'center', valign: 'top', fontFace: 'Arial'
    });
  });

  // Key stat
  slide.addShape(pres.ShapeType.rect, {
    x: 1.5, y: 4.8, w: 7, h: 1.2,
    fill: { color: colors.accent },
    line: { type: 'none' }
  });

  slide.addText('Solution: Automate evaluation with AI while keeping humans in the loop', {
    x: 1.5, y: 4.8, w: 7, h: 1.2,
    fontSize: 18, bold: true, color: '#FFFFFF',
    align: 'center', valign: 'middle', fontFace: 'Arial'
  });
}

// ========== SLIDE 3: SOLUTION OVERVIEW ==========
{
  const slide = addContentSlide(pres, 'The Solution', null);

  slide.addText('An AI agent that:', {
    x: 0.5, y: 1.1, w: 9, h: 0.35,
    fontSize: 16, bold: true, color: colors.text, fontFace: 'Arial'
  });

  const features = [
    '✅ Parses job descriptions to extract structured requirements',
    '✅ Ingests resumes (PDF/DOCX) and LinkedIn profiles',
    '✅ Applies intelligent 5-dimension scoring rubric',
    '✅ Generates transparent, explainable shortlists',
    '✅ Allows HR to override scores with audit trail',
    '✅ Produces ranked reports (JSON/PDF/HTML)'
  ];

  features.forEach((f, i) => {
    slide.addText(f, {
      x: 1, y: 1.6 + (i * 0.65), w: 8.5, h: 0.55,
      fontSize: 14, color: colors.text,
      align: 'left', fontFace: 'Arial'
    });
  });
}

// ========== SLIDE 4: AGENT ARCHITECTURE ==========
{
  const slide = addContentSlide(pres, 'Agent Architecture', null);

  // Flow diagram boxes
  const steps = [
    { y: 1.3, label: '1. INPUT', desc: 'JD + Resumes' },
    { y: 2.5, label: '2. PARSE', desc: 'Extract Data' },
    { y: 3.7, label: '3. SCORE', desc: 'Apply Rubric' },
    { y: 4.9, label: '4. RANK', desc: 'Sort Results' },
    { y: 6.1, label: '5. REPORT', desc: 'Generate Output' }
  ];

  steps.forEach((step, i) => {
    // Box
    slide.addShape(pres.ShapeType.rect, {
      x: 0.8, y: step.y, w: 1.8, h: 0.8,
      fill: { color: colors.secondary },
      line: { type: 'none' }
    });

    slide.addText(step.label, {
      x: 0.8, y: step.y + 0.05, w: 1.8, h: 0.35,
      fontSize: 12, bold: true, color: '#FFFFFF',
      align: 'center', fontFace: 'Arial'
    });

    slide.addText(step.desc, {
      x: 0.8, y: step.y + 0.4, w: 1.8, h: 0.35,
      fontSize: 10, color: '#FFFFFF',
      align: 'center', fontFace: 'Arial'
    });

    // Arrow to next
    if (i < steps.length - 1) {
      slide.addShape(pres.ShapeType.triangle, {
        x: 2.8, y: step.y + 0.3, w: 0.3, h: 0.3,
        fill: { color: colors.accent },
        line: { type: 'none' },
        rotate: 90
      });
    }
  });

  // Claude API annotation
  slide.addShape(pres.ShapeType.rect, {
    x: 3.2, y: 1.3, w: 6.3, h: 5,
    fill: { type: 'none' },
    line: { color: colors.primary, width: 2, dashType: 'dash' }
  });

  slide.addText('Claude 3.5 Sonnet API', {
    x: 3.2, y: 1.05, w: 2, h: 0.25,
    fontSize: 10, bold: true, color: colors.primary,
    align: 'left', fontFace: 'Arial'
  });

  slide.addText('• JD & Resume Parsing\n• Semantic Matching\n• Scoring with Justifications\n• Human-in-the-Loop Override', {
    x: 3.5, y: 2.2, w: 5.8, h: 3.5,
    fontSize: 12, color: colors.text,
    align: 'left', valign: 'top', fontFace: 'Arial'
  });
}

// ========== SLIDE 5: SCORING RUBRIC ==========
{
  const slide = addContentSlide(pres, 'Scoring Rubric (5 Dimensions)', null);

  const rubric = [
    { dim: 'Skills Match', weight: '30%', poor: '<30%', avg: '50-70%', excellent: '>85%' },
    { dim: 'Experience', weight: '25%', poor: 'Unrelated', avg: 'Adjacent', excellent: 'Exact + Senior' },
    { dim: 'Education', weight: '15%', poor: 'Below Min', avg: 'Meets Min', excellent: 'Exceeds + Certs' },
    { dim: 'Portfolio', weight: '20%', poor: 'No Evidence', avg: '1-2 Generic', excellent: 'Strong' },
    { dim: 'Communication', weight: '10%', poor: 'Poor/Grammar', avg: 'Adequate', excellent: 'Crisp & Clear' }
  ];

  // Header row
  const headers = ['Dimension', 'Weight', '0 (Poor)', '5 (Average)', '10 (Excellent)'];
  const colWidths = [1.5, 0.8, 1.4, 1.4, 1.5];
  let x = 0.5;

  headers.forEach((h, i) => {
    slide.addShape(pres.ShapeType.rect, {
      x: x, y: 1.2, w: colWidths[i], h: 0.4,
      fill: { color: colors.primary },
      line: { type: 'none' }
    });

    slide.addText(h, {
      x: x, y: 1.2, w: colWidths[i], h: 0.4,
      fontSize: 10, bold: true, color: '#FFFFFF',
      align: 'center', valign: 'middle', fontFace: 'Arial'
    });

    x += colWidths[i];
  });

  // Data rows
  rubric.forEach((row, rowIdx) => {
    let x = 0.5;
    const y = 1.7 + (rowIdx * 0.55);
    const bgColor = rowIdx % 2 === 0 ? '#F3F4F6' : '#FFFFFF';

    const values = [row.dim, row.weight, row.poor, row.avg, row.excellent];
    values.forEach((val, i) => {
      slide.addShape(pres.ShapeType.rect, {
        x: x, y: y, w: colWidths[i], h: 0.5,
        fill: { color: bgColor },
        line: { color: colors.muted, width: 0.5 }
      });

      slide.addText(val, {
        x: x + 0.05, y: y, w: colWidths[i] - 0.1, h: 0.5,
        fontSize: 9, color: colors.text,
        align: 'center', valign: 'middle', fontFace: 'Arial'
      });

      x += colWidths[i];
    });
  });

  // Recommendation logic
  slide.addText('Recommendation: HIRE (≥8.5)  |  MAYBE (6.5-8.4)  |  REJECT (<6.5)', {
    x: 0.5, y: 5.8, w: 9, h: 0.35,
    fontSize: 12, bold: true, color: colors.accent,
    align: 'center', fontFace: 'Arial'
  });
}

// ========== SLIDE 6: CORE FEATURES ==========
{
  const slide = addContentSlide(pres, 'Core Features', null);

  const features = [
    {
      title: 'JD Parser',
      icon: '📄',
      desc: 'Extract requirements, skills, experience level'
    },
    {
      title: 'Resume Parser',
      icon: '👤',
      desc: 'Parse PDF/DOCX, extract structured data'
    },
    {
      title: 'Semantic Matching',
      icon: '🧠',
      desc: 'Compare candidate vs JD using Claude'
    },
    {
      title: 'Transparent Scoring',
      icon: '⭐',
      desc: '5 dimensions with justifications'
    },
    {
      title: 'Ranked Shortlist',
      icon: '📊',
      desc: 'Candidates sorted by weighted score'
    },
    {
      title: 'Human-in-the-Loop',
      icon: '✋',
      desc: 'HR can override scores with audit trail'
    }
  ];

  features.forEach((f, i) => {
    const row = Math.floor(i / 2);
    const col = i % 2;
    const x = 0.5 + (col * 4.7);
    const y = 1.3 + (row * 1.5);

    // Icon
    slide.addShape(pres.ShapeType.ellipse, {
      x: x, y: y, w: 0.5, h: 0.5,
      fill: { color: colors.secondary },
      line: { type: 'none' }
    });

    slide.addText(f.icon, {
      x: x, y: y, w: 0.5, h: 0.5,
      fontSize: 24, align: 'center', valign: 'middle'
    });

    // Title
    slide.addText(f.title, {
      x: x + 0.7, y: y, w: 3.8, h: 0.3,
      fontSize: 13, bold: true, color: colors.text, fontFace: 'Arial'
    });

    // Description
    slide.addText(f.desc, {
      x: x + 0.7, y: y + 0.35, w: 3.8, h: 0.7,
      fontSize: 11, color: colors.muted, fontFace: 'Arial'
    });
  });
}

// ========== SLIDE 7: SAMPLE RESULTS ==========
{
  const slide = addContentSlide(pres, 'Sample Results: Shortlist', null);

  slide.addText('Senior Python Developer Role - Top 3 Candidates', {
    x: 0.5, y: 1.1, w: 9, h: 0.3,
    fontSize: 12, italic: true, color: colors.muted, fontFace: 'Arial'
  });

  const candidates = [
    { rank: 1, name: 'Alex Chen', score: '9.2', rec: 'HIRE', skills: '8 yrs AI infrastructure' },
    { rank: 2, name: 'John Smith', score: '8.5', rec: 'HIRE', skills: '6 yrs Python & AI' },
    { rank: 3, name: 'Sarah Johnson', score: '6.8', rec: 'MAYBE', skills: '3 yrs Python dev' }
  ];

  candidates.forEach((c, i) => {
    const y = 1.6 + (i * 1.3);

    slide.addShape(pres.ShapeType.rect, {
      x: 0.5, y: y, w: 9, h: 1.1,
      fill: { color: '#FFFFFF' },
      line: { color: colors.accent, width: 2 }
    });

    // Rank badge
    slide.addShape(pres.ShapeType.ellipse, {
      x: 0.7, y: y + 0.15, w: 0.4, h: 0.4,
      fill: { color: colors.accent },
      line: { type: 'none' }
    });

    slide.addText(`#${c.rank}`, {
      x: 0.7, y: y + 0.15, w: 0.4, h: 0.4,
      fontSize: 16, bold: true, color: '#FFFFFF',
      align: 'center', valign: 'middle', fontFace: 'Arial'
    });

    // Name & score
    slide.addText(c.name, {
      x: 1.3, y: y + 0.1, w: 4, h: 0.35,
      fontSize: 14, bold: true, color: colors.text, fontFace: 'Arial'
    });

    slide.addText(c.skills, {
      x: 1.3, y: y + 0.5, w: 4, h: 0.35,
      fontSize: 11, color: colors.muted, fontFace: 'Arial'
    });

    // Score badge
    const recColor = c.rec === 'HIRE' ? colors.accent : (c.rec === 'MAYBE' ? '#F59E0B' : '#EF4444');
    slide.addShape(pres.ShapeType.rect, {
      x: 7.5, y: y + 0.2, w: 1.8, h: 0.7,
      fill: { color: recColor },
      line: { type: 'none' }
    });

    slide.addText(`${c.score}/10\n${c.rec}`, {
      x: 7.5, y: y + 0.2, w: 1.8, h: 0.7,
      fontSize: 12, bold: true, color: '#FFFFFF',
      align: 'center', valign: 'middle', fontFace: 'Arial'
    });
  });
}

// ========== SLIDE 8: SECURITY & RISK MITIGATION ==========
{
  const slide = addContentSlide(pres, 'Security & Risk Mitigation', null);

  const risks = [
    { risk: '🔒 Prompt Injection', mitigation: 'Structured output (Pydantic), input validation' },
    { risk: '🔐 Data Privacy/PII', mitigation: 'Local processing, data masking, no plaintext to API' },
    { risk: '🔑 API Key Exposure', mitigation: '.env file, .gitignore, secrets manager in prod' },
    { risk: '🎰 Hallucination', mitigation: 'JSON schema validation, confidence thresholds, human review' }
  ];

  risks.forEach((r, i) => {
    const y = 1.3 + (i * 1.1);

    slide.addShape(pres.ShapeType.rect, {
      x: 0.5, y: y, w: 4.3, h: 0.9,
      fill: { color: '#FEE2E2' },
      line: { color: '#DC2626', width: 1 }
    });

    slide.addText(r.risk, {
      x: 0.7, y: y + 0.1, w: 3.9, h: 0.35,
      fontSize: 12, bold: true, color: '#DC2626', fontFace: 'Arial'
    });

    slide.addShape(pres.ShapeType.rect, {
      x: 5.2, y: y, w: 4.3, h: 0.9,
      fill: { color: '#DBEAFE' },
      line: { color: '#0284C7', width: 1 }
    });

    slide.addText(r.mitigation, {
      x: 5.4, y: y + 0.15, w: 3.9, h: 0.6,
      fontSize: 11, color: '#1E40AF', fontFace: 'Arial'
    });
  });
}

// ========== SLIDE 9: TECHNOLOGY STACK ==========
{
  const slide = addContentSlide(pres, 'Technology Stack & Justification', null);

  const techs = [
    { layer: 'LLM', choice: 'Claude 3.5 Sonnet', why: 'Superior reasoning, 200K context, cost-effective' },
    { layer: 'Framework', choice: 'Native Anthropic SDK', why: 'Direct API, simpler, fewer dependencies' },
    { layer: 'Validation', choice: 'Pydantic', why: 'Type-safe, prevents hallucinations' },
    { layer: 'Resume Parse', choice: 'PyPDF2 + python-docx', why: 'Lightweight, local processing' },
    { layer: 'Report Gen', choice: 'ReportLab, Jinja2', why: 'PDF/HTML output with custom styling' }
  ];

  const colWidths = [1.8, 2.5, 5.2];
  const headers = ['Layer', 'Technology', 'Justification'];
  let x = 0.5;

  headers.forEach((h, i) => {
    slide.addShape(pres.ShapeType.rect, {
      x: x, y: 1.2, w: colWidths[i], h: 0.4,
      fill: { color: colors.accent },
      line: { type: 'none' }
    });

    slide.addText(h, {
      x: x, y: 1.2, w: colWidths[i], h: 0.4,
      fontSize: 11, bold: true, color: '#FFFFFF',
      align: 'center', valign: 'middle', fontFace: 'Arial'
    });

    x += colWidths[i];
  });

  techs.forEach((t, i) => {
    let x = 0.5;
    const y = 1.7 + (i * 0.55);

    const values = [t.layer, t.choice, t.why];
    values.forEach((val, j) => {
      slide.addShape(pres.ShapeType.rect, {
        x: x, y: y, w: colWidths[j], h: 0.5,
        fill: { color: i % 2 === 0 ? '#F9FAFB' : '#FFFFFF' },
        line: { color: colors.muted, width: 0.5 }
      });

      slide.addText(val, {
        x: x + 0.05, y: y + 0.02, w: colWidths[j] - 0.1, h: 0.46,
        fontSize: 10, color: colors.text,
        align: 'left', valign: 'middle', fontFace: 'Arial'
      });

      x += colWidths[j];
    });
  });
}

// ========== SLIDE 10: KEY LEARNINGS & FUTURE WORK ==========
{
  const slide = addContentSlide(pres, 'Key Learnings & Future Work', null);

  // Learnings
  slide.addText('Key Learnings:', {
    x: 0.5, y: 1.1, w: 4.5, h: 0.3,
    fontSize: 14, bold: true, color: colors.text, fontFace: 'Arial'
  });

  const learnings = [
    '✅ Structured outputs are critical',
    '✅ Security must be first-class',
    '✅ Human-in-the-loop builds trust',
    '✅ Transparent justifications matter'
  ];

  learnings.forEach((l, i) => {
    slide.addText(l, {
      x: 0.8, y: 1.5 + (i * 0.4), w: 4.2, h: 0.35,
      fontSize: 12, color: colors.text, fontFace: 'Arial'
    });
  });

  // Future Work
  slide.addText('Future Enhancements:', {
    x: 5.2, y: 1.1, w: 4.3, h: 0.3,
    fontSize: 14, bold: true, color: colors.text, fontFace: 'Arial'
  });

  const future = [
    '🔄 LinkedIn integration (RapidAPI)',
    '⚡ Async processing for 100+ resumes',
    '🌍 Multilingual support',
    '🎯 Fine-tuned domain models'
  ];

  future.forEach((f, i) => {
    slide.addText(f, {
      x: 5.5, y: 1.5 + (i * 0.4), w: 4, h: 0.35,
      fontSize: 12, color: colors.text, fontFace: 'Arial'
    });
  });

  // Bottom CTA
  slide.addShape(pres.ShapeType.rect, {
    x: 1.5, y: 5.8, w: 7, h: 0.8,
    fill: { color: colors.accent },
    line: { type: 'none' }
  });

  slide.addText('GitHub: github.com/yourname/hr-shortlisting-agent', {
    x: 1.5, y: 5.8, w: 7, h: 0.8,
    fontSize: 16, bold: true, color: '#FFFFFF',
    align: 'center', valign: 'middle', fontFace: 'Arial'
  });
}

// Save presentation
pres.writeFile('HR_Resume_Shortlisting_Agent_Presentation.pptx');
console.log('✅ Presentation created: HR_Resume_Shortlisting_Agent_Presentation.pptx');
