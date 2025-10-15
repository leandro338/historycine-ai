// === HEADER ESCONDENDO AO ROLAR ===
let lastScroll = 0;
const header = document.querySelector('header');

window.addEventListener('scroll', () => {
  const currentScroll = window.pageYOffset;
  if (currentScroll <= 0) {
    header.style.top = '0';
    return;
  }
  if (currentScroll > lastScroll) {
    header.style.top = '-120px';
  } else {
    header.style.top = '0';
  }
  lastScroll = currentScroll;
});

// === KEbab Menu Interativo ===
const kebabMenu = document.getElementById('kebabMenu');
const kebabButton = document.getElementById('kebabButton');
const kebabDropdown = document.getElementById('kebabDropdown');

if (kebabButton && kebabMenu) {
  kebabButton.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = kebabMenu.classList.toggle('open');
    kebabButton.setAttribute('aria-expanded', isOpen ? 'true' : 'false');
    kebabDropdown.setAttribute('aria-hidden', isOpen ? 'false' : 'true');
  });

  // fechar clicando fora
  document.addEventListener('click', (e) => {
    if (!kebabMenu.contains(e.target)) {
      kebabMenu.classList.remove('open');
      kebabButton.setAttribute('aria-expanded', 'false');
      kebabDropdown.setAttribute('aria-hidden', 'true');
    }
  });

  // fechar com ESC
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      kebabMenu.classList.remove('open');
      kebabButton.setAttribute('aria-expanded', 'false');
      kebabDropdown.setAttribute('aria-hidden', 'true');
      kebabButton.focus();
    }
  });

  // fechar ao clicar em um link
  kebabDropdown.querySelectorAll('a').forEach(a => {
    a.addEventListener('click', () => {
      kebabMenu.classList.remove('open');
      kebabButton.setAttribute('aria-expanded', 'false');
      kebabDropdown.setAttribute('aria-hidden', 'true');
    });
  });
}
