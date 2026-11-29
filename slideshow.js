const stage = document.getElementById("slide-stage");
const caption = document.getElementById("slide-caption");
const counter = document.getElementById("slide-counter");
const durationMeta = document.querySelector('meta[name="slideshow-duration"]');
const duration = Number(durationMeta?.content || 5) * 1000;
let photos = [];
let current = 0;
let shownId = null;

function showEmpty() {
  stage.innerHTML = '<div class="empty-state"><div class="heart">♡</div><h1>Welcome!</h1><p>Our visitor memories will appear here.</p></div>';
  caption.textContent = "Waiting for photos";
  counter.textContent = "";
  shownId = null;
}
function showPhoto() {
  if (!photos.length) return showEmpty();
  if (current >= photos.length) current = 0;
  const photo = photos[current];
  stage.innerHTML = "";
  const wrapper = document.createElement("div");
  wrapper.style.textAlign = "center";
  const img = document.createElement("img");
  img.src = photo.url;
  img.alt = "Photo shared by a visitor";
  const info = document.createElement("div");
  info.className = "slide-info";
  info.textContent = `Shared by ${photo.visitor}`;
  wrapper.append(img, info);
  stage.appendChild(wrapper);
  caption.textContent = "A memory shared with us";
  counter.textContent = `${current + 1} / ${photos.length}`;
  shownId = photo.id;
  current = (current + 1) % photos.length;
}
async function refreshPhotos() {
  try {
    const response = await fetch("/api/photos", {cache: "no-store"});
    if (!response.ok) return;
    const latest = await response.json();
    const oldShown = shownId;
    photos = latest;
    if (!photos.length) return showEmpty();
    if (oldShown !== null) {
      const index = photos.findIndex(photo => photo.id === oldShown);
      if (index >= 0) current = (index + 1) % photos.length;
      else current = 0;
    } else if (current >= photos.length) current = 0;
  } catch (error) {
    console.error("Could not refresh slideshow photos", error);
  }
}
(async function start() {
  await refreshPhotos();
  showPhoto();
  setInterval(showPhoto, duration);
  setInterval(refreshPhotos, 5000);
})();
