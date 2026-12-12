export const datasetsUrl = 'https://huggingface.co/api/datasets?author=LeTG&limit=100';
const format = new Intl.NumberFormat('en', { notation: 'compact' });

export async function updateDownloads(cards, fetchDatasets = fetch, signal = AbortSignal.timeout(5000)) {
  try {
    const response = await fetchDatasets(datasetsUrl, {
      headers: { Accept: 'application/json' },
      credentials: 'omit',
      signal,
    });
    if (!response.ok) return;
    const datasets = await response.json();
    if (!Array.isArray(datasets)) return;

    const downloads = new Map();
    for (const dataset of datasets) {
      if (typeof dataset?.id === 'string' &&
          Number.isSafeInteger(dataset.downloads) && dataset.downloads >= 0) {
        downloads.set(dataset.id, dataset.downloads);
      }
    }

    for (const card of cards) {
      const count = downloads.get(card.dataset.dataset);
      const field = card.querySelector('[data-downloads]');
      if (count === undefined || !field) continue;
      field.textContent = `${format.format(count)} downloads`;
      field.hidden = false;
    }
  } catch {
    // The curated catalogue and dataset links work independently of live counts.
  }
}

if (typeof document !== 'undefined') {
  void updateDownloads(document.querySelectorAll('[data-dataset]'));
}
