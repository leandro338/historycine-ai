const layers = document.querySelectorAll('.bg-layer, .bg-layer-next');
const images = ['./bbb.jpg', './aaa.jpg', './hhh.webp', './fff.jpg', './lll.jpg', './mmm.jpg'];
let index = 0;

setInterval(() => {
  const current = layers[0];
  const next = layers[1];

  index = (index + 1) % images.length;
  next.style.backgroundImage = `url('${images[index]}')`;

  // fade
  current.classList.remove('active');
  next.classList.add('active');

  // swap layers
  layers[0].classList.remove('active'); // garante que a camada anterior está opaca
  [layers[0], layers[1]] = [layers[1], layers[0]];
}, 5000); // troca a cada 5s
