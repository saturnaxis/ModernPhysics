// Only the accepted Rutherford iframe; do not alter existing activities.
(() => {
  function start() {
    const frame = document.querySelector('iframe[src$="/rutherford-interactive.html"]');
    if (!frame) return;
    let observer, pending = false;
    function fit() {
      pending = false;
      if (!frame.getClientRects().length || !frame.clientWidth) return;
      const body = frame.contentDocument?.body;
      if (!body) return;
      const h = Math.ceil(body.getBoundingClientRect().height);
      if (h > 0 && Math.abs(frame.clientHeight - h) > 1) frame.style.height = `${h}px`;
    }
    function schedule() { if (!pending) { pending = true; requestAnimationFrame(fit); } }
    function attach() {
      observer?.disconnect();
      const body = frame.contentDocument?.body;
      if (body) { observer = new ResizeObserver(schedule); observer.observe(body); }
      schedule();
    }
    frame.addEventListener('load', attach);
    const outer = new ResizeObserver(schedule); outer.observe(frame);
    frame.closest('.sd-tab-set')?.addEventListener('change', schedule);
    window.addEventListener('resize', schedule);
    attach();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start, {once:true}); else start();
})();
