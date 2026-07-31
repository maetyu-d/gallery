(() => {
  const gallery = document.querySelector('#gallery');
  const status = document.querySelector('#gallery-status');
  const dialog = document.querySelector('#lightbox');
  const image = document.querySelector('#lightbox-image');
  const title = document.querySelector('#lightbox-title');
  const description = document.querySelector('#lightbox-description');
  const number = document.querySelector('#lightbox-number');
  const previous = document.querySelector('.lightbox-previous');
  const next = document.querySelector('.lightbox-next');
  const close = document.querySelector('.lightbox-close');
  let artworks = [], active = -1, lastTrigger = null, touchStartX = 0;

  const displayPath = (path) => new URL(path, document.baseURI).href;
  const hashId = () => decodeURIComponent(location.hash.replace(/^#artwork=/, ''));
  const setHash = (id) => history.pushState(null, '', `#artwork=${encodeURIComponent(id)}`);
  const clearHash = () => history.pushState(null, '', location.pathname + location.search);
  const caption = (artwork) => artwork.date ? `${artwork.date}${artwork.category ? ` · ${artwork.category}` : ''}` : artwork.category;

  function render() {
    gallery.replaceChildren(...artworks.map((artwork, index) => {
      const article = document.createElement('article'); article.className = 'artwork';
      const button = document.createElement('button'); button.type = 'button'; button.className = 'artwork-button'; button.dataset.index = index;
      button.setAttribute('aria-label', `View ${artwork.title || 'untitled artwork'}`);
      const thumb = new Image(); thumb.src = displayPath(artwork.thumbnail); thumb.alt = artwork.alt || 'TODO: Add descriptive alt text.'; thumb.loading = 'lazy'; thumb.decoding = 'async'; thumb.width = artwork.width || 600; thumb.height = artwork.height || 600;
      const meta = document.createElement('p'); meta.className = 'artwork-caption';
      const name = document.createElement('strong'); name.textContent = artwork.title || '';
      const detail = document.createElement('span'); detail.textContent = caption(artwork) || '';
      meta.append(name, detail); button.append(thumb); article.append(button, meta); return article;
    }));
    status.textContent = `${artworks.length} artworks loaded.`;
  }
  function show(index, writeHash = true) {
    if (!artworks.length) return; active = (index + artworks.length) % artworks.length;
    const artwork = artworks[active]; image.src = displayPath(artwork.image); image.alt = artwork.alt || 'TODO: Add descriptive alt text.';
    title.textContent = artwork.title || 'Untitled'; description.textContent = artwork.description || ''; number.textContent = `${active + 1} / ${artworks.length}`;
    if (!dialog.open) { lastTrigger = document.activeElement; dialog.showModal(); close.focus(); }
    if (writeHash) setHash(artwork.id);
  }
  function hide(writeHash = true) { if (!dialog.open) return; dialog.close(); image.removeAttribute('src'); if (writeHash) clearHash(); if (lastTrigger?.focus) lastTrigger.focus(); }
  gallery.addEventListener('click', (event) => { const button = event.target.closest('.artwork-button'); if (button) show(Number(button.dataset.index)); });
  previous.addEventListener('click', () => show(active - 1)); next.addEventListener('click', () => show(active + 1)); close.addEventListener('click', () => hide());
  dialog.addEventListener('cancel', (event) => { event.preventDefault(); hide(); });
  dialog.addEventListener('click', (event) => { if (event.target === dialog) hide(); });
  dialog.addEventListener('keydown', (event) => { if (event.key === 'Escape') { event.preventDefault(); hide(); } if (event.key === 'ArrowLeft') { event.preventDefault(); show(active - 1); } if (event.key === 'ArrowRight') { event.preventDefault(); show(active + 1); } });
  dialog.addEventListener('touchstart', (event) => { touchStartX = event.changedTouches[0].screenX; }, { passive: true });
  dialog.addEventListener('touchend', (event) => { const delta = event.changedTouches[0].screenX - touchStartX; if (Math.abs(delta) > 45) show(active + (delta < 0 ? 1 : -1)); }, { passive: true });
  window.addEventListener('hashchange', () => { const index = artworks.findIndex((work) => work.id === hashId()); if (index >= 0) show(index, false); else if (dialog.open) hide(false); });
  fetch('artworks.json', { cache: 'no-store' }).then((response) => { if (!response.ok) throw new Error(response.status); return response.json(); }).then((data) => { artworks = data; render(); const index = artworks.findIndex((work) => work.id === hashId()); if (index >= 0) show(index, false); }).catch(() => { gallery.innerHTML = '<p class="notice">The artworks could not be loaded. Please try again later.</p>'; });
})();
