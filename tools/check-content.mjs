// Prüft alle Formeln in den Inhalten mit KaTeX (bricht bei Syntaxfehlern ab).
import katex from 'katex';
import { readFileSync, readdirSync } from 'node:fs';
let n = 0, bad = 0;
const check = (tex, where, display) => {
  n++;
  try { katex.renderToString(tex, { throwOnError: true, displayMode: display, strict: 'warn' }); }
  catch (e) { bad++; console.log(`✗ ${where}: ${e.message}\n   ${tex}`); }
};
const scan = (s, where) => {
  if (typeof s !== 'string') return;
  for (const m of s.matchAll(/\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g)) check(m[1] ?? m[2], where, !!m[1]);
};
for (const course of readdirSync('content', { withFileTypes: true }).filter(d => d.isDirectory() && d.name !== 'src')) {
  for (const f of readdirSync(`content/${course.name}`)) {
    const data = JSON.parse(readFileSync(`content/${course.name}/${f}`, 'utf8'));
    for (const c of data) {
      if (f === 'formeln.json') { check(c.tex, `${f} ${c.title}`, true); continue; }
      for (const k of ['prompt', 'answer', 'explain', 'given', 'hint', 'title']) scan(c[k], `${c.id}.${k}`);
      for (const o of c.options ?? []) scan(o, `${c.id}.option`);
      if (c.unit) check(`\\mathrm{${c.unit}}`, `${c.id}.unit`, false);
    }
  }
}
console.log(`${n} Formeln geprüft, ${bad} Fehler`);
process.exit(bad ? 1 : 0);
