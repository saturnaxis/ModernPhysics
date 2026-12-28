// One reading preference across chapters. Never rewrite highlighted code or clipboard text.
(() => {
  const key = 'ModernPhysics.codeWrap';
  // Mark only separators in the outer call. Brackets, strings and comments
  // can contain commas that do not separate arguments.
  function separators(line) {
    const ends = [];
    let depth = 0, quote = '';
    for (let i = 0; i < line.length; i++) {
      const c = line[i];
      if (quote) {
        if (c === '\\') i++;
        else if (c === quote) quote = '';
      } else if (c === '"' || c === "'") quote = c;
      else if (c === '#') break;
      else if ('([{'.includes(c)) depth++;
      else if (')]}'.includes(c)) depth--;
      else if (c === ',' && depth === 1) ends.push(i + 1);
    }
    return ends;
  }

  // Select the penultimate fitting separator when that line is already
  // at least 75% full; otherwise select the last fitting separator.
  function chooseBreaks(text, points, columns) {
    const breaks = [];
    let start = 0;
    const indent = Math.min(Math.max(0, text.search(/\S/)) + 4, Math.floor(columns / 4));
    while (start < text.length) {
      const available = columns - (start ? indent : 0);
      if (text.length - start <= available) break;
      const visible = points.filter(p => p.end > start && p.end - start <= available);
      if (!visible.length) break; // Native wrapping handles oversized arguments.
      const last = visible.at(-1), prior = visible.at(-2);
      const point = prior && prior.end - start >= .75 * available ? prior : last;
      breaks.push({point, indent});
      start = point.end;
    }
    return breaks;
  }

  function prepare(pre) {
    const walker = document.createTreeWalker(pre, NodeFilter.SHOW_TEXT);
    const nodes = [];
    let offset = 0;
    while (walker.nextNode()) {
      nodes.push({node: walker.currentNode, offset});
      offset += walker.currentNode.length;
    }
    const lines = [];
    offset = 0;
    let index = 0;
    for (const text of pre.textContent.split('\n')) {
      const points = separators(text).map(end => {
        while (nodes[index].offset + nodes[index].node.length < offset + end) index++;
        return {end, ...nodes[index], local: offset + end - nodes[index].offset};
      });
      if (points.length) lines.push({text, points});
      offset += text.length + 1;
    }
    // Insert empty markers backwards so the syntax spans and text stay intact.
    for (const point of lines.flatMap(line => line.points).reverse()) {
      const mark = document.createElement('span');
      mark.setAttribute('aria-hidden', 'true');
      point.node.splitText(point.local).before(mark);
      point.mark = mark;
    }
    return lines;
  }

  function trackWidth(pre) {
    const context = document.createElement('canvas').getContext('2d');
    if (!context || typeof ResizeObserver !== 'function') return;
    const lines = prepare(pre);
    if (!lines.length) return;
    let previous = 0;
    function layout() {
      const style = getComputedStyle(pre);
      context.font = style.fontWeight + ' ' + style.fontSize + ' ' + style.fontFamily;
      const width = pre.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
      const columns = Math.floor(width / context.measureText('0').width);
      if (!Number.isFinite(columns) || columns < 1 || columns === previous) return;
      previous = columns;
      for (const {text, points} of lines) {
        for (const point of points) point.mark.className = '';
        for (const cut of chooseBreaks(text, points, columns)) {
          cut.point.mark.className = 'etamu-break';
          cut.point.mark.style.setProperty('--continuation', cut.indent + 'ch');
        }
      }
    }
    new ResizeObserver(layout).observe(pre);
    if (document.fonts) document.fonts.ready.then(layout);
    layout();
  }

  function install() {
    const blocks = document.querySelectorAll('.cell_input .highlight pre, .highlight-ipython3 pre, .highlight-python pre');
    if (!blocks.length) return;
    let wrap = true;
    try { wrap = localStorage.getItem(key) !== 'off'; } catch {}
    const buttons = [];
    function apply() {
      document.documentElement.classList.toggle('etamu-wrap', wrap);
      for (const button of buttons) {
        button.setAttribute('aria-pressed', String(wrap));
        button.title = 'Toggle word wrap';
      }
    }
    for (const pre of blocks) {
      if (pre.closest('.cell_output')) continue;
      const box = pre.closest('.highlight');
      if (!box || box.classList.contains('etamu-code')) continue;
      trackWidth(pre);
      box.classList.add('etamu-code');
      const button = document.createElement('button');
      button.type = 'button';
      button.className = 'etamu-wrap-button';
      button.innerHTML = `<svg aria-hidden="true" focusable="false" width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        <path d="M3 5h18M3 11h14a4 4 0 0 1 0 8h-5m3-3-3 3 3 3M3 18h4"/>
      </svg>`;
      button.setAttribute('aria-label', 'Wrap code lines in all cells');
      button.addEventListener('click', () => {
        wrap = !wrap;
        apply();
        try { localStorage.setItem(key, wrap ? 'on' : 'off'); } catch {}
      });
      box.append(button);
      buttons.push(button);
    }
    apply();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', install);
  else install();
})();
