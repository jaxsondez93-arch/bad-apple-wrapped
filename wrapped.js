import stats from './stats.js';

const story = document.querySelector('#story');
const film = document.querySelector('#film');
const nav = [...document.querySelectorAll('.chapters button')];
const eyebrow = document.querySelector('#eyebrow');
const headline = document.querySelector('#headline');
const detail = document.querySelector('#detail');
const counter = document.querySelector('#story-index');
const timecode = document.querySelector('#timecode');
const play = document.querySelector('#play');
const playLabel = document.querySelector('#play-label');
const playIcon = document.querySelector('#play-icon');
const previous = document.querySelector('#previous');
const next = document.querySelector('#next');
const status = document.querySelector('#status');
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');

function time(seconds) {
  const whole = Math.floor(seconds);
  return `${Math.floor(whole / 60)}:${String(whole % 60).padStart(2, '0')}`;
}

const cards = [
  { offset: 0, category: 'YOUR TOP TRACK', title: 'Bad Apple', accent: '!!', detail: 'One track. A whole world in black and white.' },
  { offset: 40, category: 'FRAMES PLAYED', title: stats.frames.toLocaleString('en-US'), accent: '', detail: `All played at ${stats.fps} frames per second.` },
  { offset: 80, category: 'THE BRIGHT SIDE', title: String(stats.lightPercent), accent: '%', detail: 'The share of sampled pixels on the light side of middle gray.' },
  { offset: 122, category: 'PEAK MOTION', title: time(stats.peakMotionStart), accent: '', detail: `In the busiest five seconds, ${stats.peakMotionPercent}% of sampled pixels flip between light and dark per frame.` },
  { offset: 174, category: 'THAT’S A WRAP', title: time(stats.seconds), accent: '', detail: 'One track, two shades, no credits.' },
];

let active = -1;
let pendingSeek = null;
let motion = null;

function setCard(index) {
  if (active === index) return;
  active = index;
  const card = cards[index];
  const page = String(index + 1).padStart(2, '0');
  story.dataset.chapter = index;
  eyebrow.textContent = `${page} / ${card.category}`;
  const accent = document.createElement('span');
  accent.textContent = card.accent;
  headline.replaceChildren(card.title, accent);
  detail.textContent = card.detail;
  counter.textContent = `${page} / 05`;
  previous.disabled = index === 0;
  next.disabled = index === cards.length - 1;
  nav.forEach((button, i) => {
    if (i === index) button.setAttribute('aria-current', 'step');
    else button.removeAttribute('aria-current');
  });
  motion?.cancel();
  if (!reduceMotion.matches) {
    motion = headline.animate([{ opacity: .55, transform: 'translateY(.13em)' }, { opacity: 1, transform: 'none' }],
      { duration: 250, easing: 'ease-out' });
  }
}

function syncTime() {
  const seconds = film.currentTime;
  let index = 0;
  for (let i = 1; i < cards.length && cards[i].offset <= seconds; ++i) index = i;
  if (pendingSeek === null) setCard(index);
  timecode.textContent = time(seconds);
  for (let i = 0; i < cards.length; ++i) {
    const start = cards[i].offset;
    const end = cards[i + 1]?.offset ?? stats.seconds;
    const progress = Math.max(0, Math.min(1, (seconds - start) / (end - start)));
    nav[i].style.setProperty('--progress', `${progress * 100}%`);
  }
}

function selectStory(index) {
  pendingSeek = cards[index].offset;
  setCard(index);
  if (film.readyState >= 1) {
    film.currentTime = pendingSeek;
    pendingSeek = null;
    syncTime();
  }
}

function report(text) {
  status.textContent = text;
  status.hidden = !text;
}

function updateTransport() {
  playIcon.textContent = film.paused ? '▶' : 'Ⅱ';
  playLabel.textContent = film.ended ? 'Replay film' : film.paused ? 'Play film' : 'Pause film';
}

nav.forEach((button, i) => button.addEventListener('click', () => selectStory(i)));
previous.addEventListener('click', () => selectStory(active - 1));
next.addEventListener('click', () => selectStory(active + 1));
play.addEventListener('click', async () => {
  report('');
  if (!film.paused) {
    film.pause();
    return;
  }
  try {
    await film.play();
  } catch (error) {
    if (error.name !== 'AbortError') report('The film could not start. Try reloading the page.');
  }
});
film.addEventListener('loadedmetadata', () => {
  if (pendingSeek !== null) {
    film.currentTime = pendingSeek;
    pendingSeek = null;
  }
  syncTime();
});
film.addEventListener('timeupdate', syncTime);
film.addEventListener('seeked', syncTime);
film.addEventListener('playing', updateTransport);
film.addEventListener('pause', updateTransport);
film.addEventListener('ended', updateTransport);
film.addEventListener('error', () => report('The film could not be loaded.'));
if (film.error) report('The film could not be loaded.');
syncTime();
