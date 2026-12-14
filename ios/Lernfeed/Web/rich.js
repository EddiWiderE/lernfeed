// Gleicher Text-Renderer wie src/lib/md.ts der Web-App (fett, kursiv, Listen, KaTeX).
(function () {
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const tex = (src, display) => {
    try { return katex.renderToString(src, { displayMode: display, throwOnError: false, strict: false }); }
    catch (e) { return esc(src); }
  };
  const inline = (s) => esc(s)
    .replace(/\*\*(.+?)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[\s(])\*(?!\s)(.+?)\*(?=[\s).,:;!?]|$)/g, '$1<em>$2</em>');
  function render(text) {
    if (!text) return '';
    const out = [];
    for (const p of text.split(/(\$\$[\s\S]+?\$\$|\$[^$\n]+?\$)/g)) {
      if (p.startsWith('$$') && p.endsWith('$$') && p.length > 4) out.push(tex(p.slice(2, -2), true));
      else if (p.startsWith('$') && p.endsWith('$') && p.length > 2) out.push(tex(p.slice(1, -1), false));
      else out.push(inline(p));
    }
    const res = []; let inList = false;
    for (const l of out.join('').split('\n')) {
      const m = l.match(/^\s*- (.*)$/);
      if (m) { if (!inList) { res.push('<ul>'); inList = true; } res.push('<li>' + m[1] + '</li>'); continue; }
      if (inList) { res.push('</ul>'); inList = false; }
      res.push(l === '' ? '<div class="gap"></div>' : '<p>' + l + '</p>');
    }
    if (inList) res.push('</ul>');
    return res.join('');
  }
  function report() {
    const h = Math.ceil(document.getElementById('c').getBoundingClientRect().height);
    try { window.webkit.messageHandlers.size.postMessage(h); } catch (e) {}
  }
  window.show = function (text) {
    document.getElementById('c').innerHTML = render(text);
    report();
    new ResizeObserver(report).observe(document.getElementById('c'));
    if (document.fonts) document.fonts.ready.then(report);
  };
})();
