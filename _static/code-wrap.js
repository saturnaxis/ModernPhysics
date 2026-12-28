// One reading preference across chapters. Never rewrite highlighted code or clipboard text.
(() => {
  const key = 'ModernPhysics.codeWrap';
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
