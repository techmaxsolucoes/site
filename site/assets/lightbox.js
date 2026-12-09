/* Lightbox sem dependências: clique na imagem abre em tela cheia. */
(function () {
  var imgs = Array.prototype.slice.call(document.querySelectorAll('figure img'));
  if (!imgs.length) return;

  var lb = document.createElement('div');
  lb.className = 'lb';
  lb.setAttribute('role', 'dialog');
  lb.setAttribute('aria-modal', 'true');
  lb.setAttribute('aria-label', 'Imagem ampliada');
  lb.innerHTML =
    '<button class="close" aria-label="Fechar (Esc)">×</button>' +
    '<img alt="">' +
    '<div class="cap"></div>' +
    '<div class="hint">clique na imagem para ver em tamanho real · esc fecha</div>';
  document.body.appendChild(lb);

  var img = lb.querySelector('img');
  var cap = lb.querySelector('.cap');
  var closeBtn = lb.querySelector('.close');
  var opener = null;

  function open(figure) {
    var source = figure.querySelector('img');
    if (!source) return;
    opener = source;
    img.src = source.currentSrc || source.src;
    img.alt = source.alt || '';
    var figcap = figure.querySelector('figcaption');
    cap.textContent = figcap ? figcap.textContent.trim() : '';
    lb.classList.add('on');
    lb.classList.remove('actual');
    document.body.style.overflow = 'hidden';
    closeBtn.focus();
  }

  function close() {
    lb.classList.remove('on', 'actual');
    document.body.style.overflow = '';
    img.removeAttribute('src');
    if (opener) opener.focus();
  }

  imgs.forEach(function (source) {
    source.addEventListener('click', function () {
      var figure = source.closest('figure');
      if (figure) open(figure);
    });
    source.setAttribute('tabindex', '0');
    source.setAttribute('role', 'button');
    source.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        var figure = source.closest('figure');
        if (figure) open(figure);
      }
    });
  });

  closeBtn.addEventListener('click', close);
  lb.addEventListener('click', function (e) {
    if (e.target === lb) close();
    if (e.target === img) lb.classList.toggle('actual');
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && lb.classList.contains('on')) close();
  });
})();
