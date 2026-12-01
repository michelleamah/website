/* ════════════════════════════════════════════════
   ♡ portfolio interactions
   - theme toggle (saves to localStorage)
   - background music play/pause
   ════════════════════════════════════════════════ */

const root = document.documentElement;
const themeToggle = document.getElementById('theme-toggle');
const musicBtn = document.getElementById('music-toggle');
const audio = document.getElementById('bg-music');
const songLabel = document.getElementById('song-label');

window.addEventListener('DOMContentLoaded', () => {
  if (window.lucide) lucide.createIcons();
  document.getElementById('year').textContent = new Date().getFullYear();
});

// ───── theme toggle ─────
function applyTheme(mode) {
  root.dataset.theme = mode;
  const icon = themeToggle.querySelector('[data-lucide]');
  if (icon) icon.setAttribute('data-lucide', mode === 'dark' ? 'sun' : 'moon');
  if (window.lucide) lucide.createIcons();
}

applyTheme(localStorage.getItem('theme') || 'light');

themeToggle.addEventListener('click', () => {
  const next = root.dataset.theme === 'dark' ? 'light' : 'dark';
  applyTheme(next);
  localStorage.setItem('theme', next);
});

// ───── music toggle ─────
audio.volume = 0.3;

function setMusicIcon(name) {
  const icon = musicBtn.querySelector('[data-lucide]');
  if (icon) icon.setAttribute('data-lucide', name);
  if (window.lucide) lucide.createIcons();
}

musicBtn.addEventListener('click', () => {
  if (audio.paused) {
    audio.play().then(() => {
      musicBtn.classList.add('playing');
      songLabel.classList.add('visible');
      setMusicIcon('pause');
    }).catch(() => {
      musicBtn.title = 'add a file at assets/music.mp3 to enable ♪';
    });
  } else {
    audio.pause();
    musicBtn.classList.remove('playing');
    songLabel.classList.remove('visible');
    setMusicIcon('music-2');
  }
});
