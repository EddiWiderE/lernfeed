// Minimaler Text-Renderer: HTML escapen, **fett**, *kursiv*, Zeilenumbrüche, Listen mit "- ", LaTeX per KaTeX.
import katex from 'katex';

const esc = (s: string) =>
  s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');

function tex(src: string, display: boolean): string {
  try {
    return katex.renderToString(src, { displayMode: display, throwOnError: false, strict: false });
  } catch {
    return esc(src);
  }
}

function inline(s: string): string {
  return esc(s)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*(?!\s)(.+?)\*(?=[\s).,:;!?]|$)/g, '$1<em>$2</em>');
}

/** Wandelt den Kartentext in HTML. Formeln: $...$ inline, $$...$$ abgesetzt. */
export function render(text: string | undefined): string {
  if (!text) return '';
  const out: string[] = [];
  // Erst abgesetzte, dann Inline-Formeln herauslösen
  const parts = text.split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)/g);
  for (const p of parts) {
    if (p.startsWith('$$') && p.endsWith('$$') && p.length > 4) out.push(tex(p.slice(2, -2), true));
    else if (p.startsWith('$') && p.endsWith('$') && p.length > 2) out.push(tex(p.slice(1, -1), false));
    else out.push(inline(p));
  }
  // Absätze und Listen
  const html = out.join('');
  const lines = html.split('\n');
  const res: string[] = [];
  let inList = false;
  for (const l of lines) {
    const m = l.match(/^\s*- (.*)$/);
    if (m) {
      if (!inList) {
        res.push('<ul>');
        inList = true;
      }
      res.push(`<li>${m[1]}</li>`);
      continue;
    }
    if (inList) {
      res.push('</ul>');
      inList = false;
    }
    res.push(l === '' ? '<div class="gap"></div>' : `<p>${l}</p>`);
  }
  if (inList) res.push('</ul>');
  return res.join('');
}

/** Nur Inline-Text (für Optionen und Buttons), ohne Absätze. */
export function renderInline(text: string): string {
  return text
    .split(/(\$[^$\n]+?\$)/g)
    .map((p) => (p.startsWith('$') && p.endsWith('$') && p.length > 2 ? tex(p.slice(1, -1), false) : inline(p)))
    .join('');
}
