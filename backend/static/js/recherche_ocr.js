(function() {
  const form = document.getElementById('ocr-form');
  const input = document.getElementById('ocr-search-input');
  const clearBtn = document.getElementById('ocr-clear-btn');
  const resultsZone = document.getElementById('ocr-results-zone');
  if (!form || !input || !resultsZone) return;

  let timer = null;
  let controller = null;

  function buildUrl() {
    const params = new URLSearchParams();
    const q = input.value.trim();
    const catSelect = document.getElementById('ocr-cat-select');
    const dateDebutInput = document.getElementById('ocr-date-debut');
    const dateFinInput = document.getElementById('ocr-date-fin');
    const yearSelect = document.getElementById('ocr-year-select');
    const targetCheckbox = document.getElementById('ocr-target-checkbox');
    if (q) params.set('q', q);
    if (catSelect && catSelect.value) params.set('cat', catSelect.value);
    if (dateDebutInput && dateDebutInput.value) params.set('date_debut', dateDebutInput.value);
    if (dateFinInput && dateFinInput.value) params.set('date_fin', dateFinInput.value);
    if (yearSelect && yearSelect.value) params.set('year', yearSelect.value);
    if (targetCheckbox && targetCheckbox.checked) params.set('target', 'ocr_only');
    const qs = params.toString();
    return form.action + (qs ? '?' + qs : '');
  }

  async function runLiveSearch() {
    if (controller) controller.abort();
    controller = new AbortController();
    const url = buildUrl();
    if (clearBtn) clearBtn.classList.toggle('hidden', input.value.trim().length === 0);

    try {
      const resp = await fetch(url, { signal: controller.signal, headers: { 'X-Requested-With': 'XMLHttpRequest' } });
      if (!resp.ok) return;
      const html = await resp.text();
      const doc = new DOMParser().parseFromString(html, 'text/html');
      const nextReset = doc.getElementById('ocr-reset-wrap');
      const currentReset = document.getElementById('ocr-reset-wrap');
      const nextResults = doc.getElementById('ocr-results-zone');
      if (currentReset && nextReset) currentReset.innerHTML = nextReset.innerHTML;
      if (nextResults) resultsZone.innerHTML = nextResults.innerHTML;
      window.history.replaceState({}, '', url);
    } catch (err) {
      if (err.name !== 'AbortError') console.error(err);
    }
  }

  function resetFilters() {
    const catSelect = document.getElementById('ocr-cat-select');
    const dateDebutInput = document.getElementById('ocr-date-debut');
    const dateFinInput = document.getElementById('ocr-date-fin');
    const yearSelect = document.getElementById('ocr-year-select');
    const targetCheckbox = document.getElementById('ocr-target-checkbox');
    if (catSelect) catSelect.value = '';
    if (dateDebutInput) dateDebutInput.value = '';
    if (dateFinInput) dateFinInput.value = '';
    if (yearSelect) yearSelect.value = '';
    if (targetCheckbox) targetCheckbox.checked = false;
  }

  input.addEventListener('input', function() {
    if (clearBtn) clearBtn.classList.toggle('hidden', input.value.trim().length === 0);
    clearTimeout(timer);
    timer = setTimeout(runLiveSearch, 250);
  });

  if (clearBtn) {
    clearBtn.addEventListener('click', function() {
      input.value = '';
      input.focus();
      clearTimeout(timer);
      runLiveSearch();
    });
  }

  form.addEventListener('change', function(e) {
    if (
      e.target &&
      ['ocr-cat-select', 'ocr-date-debut', 'ocr-date-fin', 'ocr-year-select', 'ocr-target-checkbox'].includes(e.target.id)
    ) {
      clearTimeout(timer);
      runLiveSearch();
    }
  });

  form.addEventListener('click', function(e) {
    const resetFiltersLink = e.target.closest('a[data-ocr-reset]');
    if (resetFiltersLink) {
      e.preventDefault();
      resetFilters();
      clearTimeout(timer);
      runLiveSearch();
    }
  });

  resultsZone.addEventListener('click', function(e) {
    const resetAllLink = e.target.closest('a[data-ocr-reset-all]');
    if (resetAllLink) {
      e.preventDefault();
      input.value = '';
      resetFilters();
      input.focus();
      clearTimeout(timer);
      runLiveSearch();
    }
  });

  form.addEventListener('submit', function(e) {
    e.preventDefault();
    clearTimeout(timer);
    runLiveSearch();
  });
})();
