/* Carrossel sem dependências — usado na seção de operação da home. */
(function () {
  var root = document.getElementById('nfeCarousel');
  if (!root) return;

  var track = root.querySelector('.carousel-track');
  var slides = Array.prototype.slice.call(root.querySelectorAll('.carousel-slide'));
  var dots = root.querySelector('.carousel-dots');
  var prev = root.querySelector('.carousel-prev');
  var next = root.querySelector('.carousel-next');
  if (!slides.length) return;

  var index = 0;
  var timer = null;
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  slides.forEach(function (slide, i) {
    var dot = document.createElement('button');
    dot.type = 'button';
    dot.setAttribute('role', 'tab');
    dot.setAttribute('aria-label', 'Imagem ' + (i + 1) + ' de ' + slides.length);
    dot.addEventListener('click', function () {
      go(i);
      stop();
    });
    dots.appendChild(dot);
  });

  function render() {
    track.style.transform = 'translateX(-' + index * 100 + '%)';
    Array.prototype.forEach.call(dots.children, function (dot, i) {
      dot.setAttribute('aria-selected', i === index ? 'true' : 'false');
      dot.tabIndex = i === index ? 0 : -1;
    });
    slides.forEach(function (slide, i) {
      slide.setAttribute('aria-hidden', i === index ? 'false' : 'true');
    });
  }

  function go(i) {
    index = (i + slides.length) % slides.length;
    render();
  }

  function start() {
    if (reduced || timer) return;
    timer = window.setInterval(function () { go(index + 1); }, 5500);
  }

  function stop() {
    if (timer) { window.clearInterval(timer); timer = null; }
  }

  prev.addEventListener('click', function () { go(index - 1); stop(); });
  next.addEventListener('click', function () { go(index + 1); stop(); });

  root.addEventListener('mouseenter', stop);
  root.addEventListener('mouseleave', start);
  root.addEventListener('focusin', stop);
  root.addEventListener('focusout', function (e) {
    if (!root.contains(e.relatedTarget)) start();
  });

  root.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowLeft') { e.preventDefault(); go(index - 1); stop(); }
    if (e.key === 'ArrowRight') { e.preventDefault(); go(index + 1); stop(); }
  });

  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else start();
  });

  render();
  start();

  // aquece o cache das próximas telas para o slide não piscar
  var warm = function () {
    slides.forEach(function (slide) {
      var img = slide.querySelector('img');
      if (img && !img.complete) {
        img.loading = 'eager';
        img.src = img.src;
        var pre = new Image();
        pre.src = img.currentSrc || img.src;
      }
    });
  };
  if ('requestIdleCallback' in window) {
    window.requestIdleCallback(warm, { timeout: 2500 });
  } else {
    window.setTimeout(warm, 1500);
  }
})();
