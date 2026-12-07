// Click any image link inside <main> to view it over the page.
// Esc or click outside closes; Left/Right arrows step through images in the same game.
(function () {
  const links = [...document.querySelectorAll('main a[href$=".jpg"], main a[href$=".png"]')];
  if (!links.length) return;
  const box = document.createElement('dialog');
  box.className = 'lightbox';
  box.innerHTML = '<button class="lb-prev" aria-label="Previous">&#8249;</button>' +
    '<img alt=""><button class="lb-next" aria-label="Next">&#8250;</button>' +
    '<button class="lb-close" aria-label="Close">&times;</button>';
  document.body.appendChild(box);
  const img = box.querySelector('img');
  let group = [], i = 0;

  function show(n) {
    i = (n + group.length) % group.length;
    img.src = group[i].href;
    img.alt = group[i].querySelector('img')?.alt || '';
    box.querySelectorAll('.lb-prev, .lb-next').forEach(b => b.hidden = group.length < 2);
  }
  links.forEach(a => a.addEventListener('click', e => {
    e.preventDefault();
    const parent = a.closest('.shots');
    group = parent ? [...parent.querySelectorAll('a')] : [a];
    show(group.indexOf(a));
    box.showModal();
  }));
  box.querySelector('.lb-prev').onclick = () => show(i - 1);
  box.querySelector('.lb-next').onclick = () => show(i + 1);
  box.querySelector('.lb-close').onclick = () => box.close();
  box.addEventListener('click', e => { if (e.target === box) box.close(); });
  box.addEventListener('keydown', e => {
    if (e.key === 'ArrowLeft') show(i - 1);
    if (e.key === 'ArrowRight') show(i + 1);
  });
})();
