(function() {
  const cfg = window.FICHE_PDF_CONFIG;
  if (!cfg || !cfg.pdfUrl) return;

  if (typeof pdfjsLib !== 'undefined' && cfg.workerSrc) {
    pdfjsLib.GlobalWorkerOptions.workerSrc = cfg.workerSrc;
  }

  let pdfDoc = null;
  let pageNum = 1;
  let pageRendering = false;
  let pageNumPending = null;
  let scale = 1.25;
  let rotation = 0;

  const canvas = document.getElementById('pdf-render-canvas');
  const ctx = canvas ? canvas.getContext('2d') : null;
  const loadingEl = document.getElementById('pdf-loading');
  const fallbackEl = document.getElementById('pdf-fallback-box');

  function showFallback() {
    if (loadingEl) loadingEl.classList.add('hidden');
    if (canvas) canvas.classList.add('hidden');
    if (fallbackEl) {
      fallbackEl.classList.remove('hidden');
      fallbackEl.classList.add('flex');
    }
  }

  function renderPage(num) {
    if (!pdfDoc || !canvas || !ctx) return;
    pageRendering = true;

    pdfDoc.getPage(num).then(function(page) {
      const viewport = page.getViewport({ scale: scale, rotation: rotation });
      canvas.height = viewport.height;
      canvas.width = viewport.width;

      page.render({ canvasContext: ctx, viewport: viewport }).promise.then(function() {
        pageRendering = false;
        if (loadingEl) loadingEl.classList.add('hidden');
        canvas.classList.remove('hidden');
        if (pageNumPending !== null) {
          const next = pageNumPending;
          pageNumPending = null;
          renderPage(next);
        }
      });
    }).catch(function(err) {
      console.warn('Erreur rendu page PDF.js:', err);
      showFallback();
    });

    const pageNumEl = document.getElementById('pdf-page-num');
    const prevBtn = document.getElementById('pdf-prev');
    const nextBtn = document.getElementById('pdf-next');
    const zoomValEl = document.getElementById('pdf-zoom-val');

    if (pageNumEl) pageNumEl.textContent = num;
    if (prevBtn) prevBtn.disabled = (num <= 1);
    if (nextBtn) nextBtn.disabled = (num >= (pdfDoc ? pdfDoc.numPages : 1));
    if (zoomValEl) zoomValEl.textContent = Math.round(scale * 100) + '%';
  }

  function queueRenderPage(num) {
    if (pageRendering) pageNumPending = num;
    else renderPage(num);
  }

  document.addEventListener('DOMContentLoaded', function() {
    const prevBtn = document.getElementById('pdf-prev');
    const nextBtn = document.getElementById('pdf-next');
    const zoomInBtn = document.getElementById('pdf-zoom-in');
    const zoomOutBtn = document.getElementById('pdf-zoom-out');
    const fitBtn = document.getElementById('pdf-fit-width');
    const rotateBtn = document.getElementById('pdf-rotate');

    if (prevBtn) prevBtn.addEventListener('click', () => { if (pageNum > 1) queueRenderPage(--pageNum); });
    if (nextBtn) nextBtn.addEventListener('click', () => { if (pdfDoc && pageNum < pdfDoc.numPages) queueRenderPage(++pageNum); });
    if (zoomInBtn) zoomInBtn.addEventListener('click', () => { scale = Math.min(3.0, scale + 0.25); queueRenderPage(pageNum); });
    if (zoomOutBtn) zoomOutBtn.addEventListener('click', () => { scale = Math.max(0.5, scale - 0.25); queueRenderPage(pageNum); });
    if (rotateBtn) rotateBtn.addEventListener('click', () => { rotation = (rotation + 90) % 360; queueRenderPage(pageNum); });
    if (fitBtn) {
      fitBtn.addEventListener('click', () => {
        const container = document.getElementById('pdf-container');
        if (container && pdfDoc) {
          pdfDoc.getPage(pageNum).then(page => {
            const baseViewport = page.getViewport({ scale: 1.0, rotation: rotation });
            scale = Math.max(0.5, Math.min(3.0, (container.clientWidth - 48) / baseViewport.width));
            queueRenderPage(pageNum);
          });
        }
      });
    }

    if (typeof pdfjsLib !== 'undefined') {
      pdfjsLib.getDocument({ url: cfg.pdfUrl, withCredentials: true }).promise.then(pdf => {
        pdfDoc = pdf;
        const pageCountEl = document.getElementById('pdf-page-count');
        if (pageCountEl) pageCountEl.textContent = pdf.numPages;
        renderPage(pageNum);
      }).catch(() => showFallback());
    } else {
      showFallback();
    }
  });
})();

function togglePdfFullscreen() {
  const container = document.getElementById('pdf-container');
  if (!container) return;
  if (!document.fullscreenElement) {
    if (container.requestFullscreen) container.requestFullscreen();
  } else if (document.exitFullscreen) {
    document.exitFullscreen();
  }
}
