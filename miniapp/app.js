const tg = window.Telegram?.WebApp;
tg?.ready();
tg?.expand();

const templates = {
  anime: [
    "Magic Awakening", "Fantasy Warrior", "Anime Transformation",
    "Dragon Power", "Magic Aura", "Anime Hero", "Mystic World",
    "Cyber Anime", "Fantasy Princess", "Anime Cinematic"
  ],
  movie: [
    "Hollywood Intro", "Epic Hero Scene", "Slow Motion Movie",
    "Cinematic Portrait", "Action Movie Style", "Golden Hour",
    "Dark Cinematic", "Movie Trailer", "Epic Journey", "Film Look"
  ],
  real: [
    "Natural Head Movement", "Gentle Smile", "Hair Breeze",
    "Walking Motion", "Camera Zoom", "Portrait Animation",
    "Wind Effect", "Natural Blink", "Soft Camera Move",
    "Realistic Cinematic"
  ],
  dance: [
    "Dance Motion", "Music Video", "Stage Performance",
    "Neon Dance", "Slow Dance", "Rhythm Motion",
    "Concert Lights", "Street Dance", "Pop Music Style",
    "Cinematic Dance"
  ],
  nature: [
    "Forest Adventure", "Ocean Breeze", "Waterfall Scene",
    "Mountain Journey", "Sunset Travel", "Rainy Day",
    "Flower Breeze", "Magical Forest", "Beach Cinematic",
    "Nature Documentary"
  ]
};

const categoryNames = {
  anime: "Anime / Fantasy",
  movie: "Cinematic / Movie",
  real: "Realistic Motion",
  dance: "Dance / Music",
  nature: "Nature / Travel"
};

const icons = {
  anime: "✨",
  movie: "🎬",
  real: "📸",
  dance: "🎵",
  nature: "🌿"
};

let activeCategory = "anime";
let selectedTemplate = null;

const categoryBox = document.getElementById("categories");
const gallery = document.getElementById("gallery");
const photo = document.getElementById("photo");
const generate = document.getElementById("generate");
const statusText = document.getElementById("status");

function renderCategories() {
  const fragment = document.createDocumentFragment();

  Object.entries(categoryNames).forEach(([key, name]) => {
    const button = document.createElement("button");
    button.className = "category-btn";
    button.textContent = name;

    if (key === activeCategory) {
      button.classList.add("active");
    }

    button.addEventListener("click", () => {
      if (activeCategory === key) return;
      activeCategory = key;
      renderCategories();
      renderGallery();
    });

    fragment.appendChild(button);
  });

  categoryBox.replaceChildren(fragment);
}

function renderGallery() {
  const fragment = document.createDocumentFragment();
  const names = templates[activeCategory];

  document.getElementById("template-count").textContent =
    `${names.length} Styles`;

  names.forEach((name, index) => {
    const card = document.createElement("article");
    card.className = "template-card";

    if (selectedTemplate === `${activeCategory}:${index}`) {
      card.classList.add("selected");
    }

    const art = document.createElement("div");
    art.className = "template-art";
    art.textContent = icons[activeCategory];

    const info = document.createElement("div");
    info.className = "template-info";

    const heading = document.createElement("h3");
    heading.textContent = name;

    const button = document.createElement("button");
    button.className = "select-btn";
    button.textContent =
      selectedTemplate === `${activeCategory}:${index}`
        ? "Selected ✓"
        : "Select Template";

    button.addEventListener("click", () => {
      selectedTemplate = `${activeCategory}:${index}`;
      statusText.textContent = `Selected: ${name}`;
      renderGallery();
      updateGenerateButton();

      document.getElementById("upload-section")
        .scrollIntoView({ behavior: "auto" });
    });

    info.append(heading, button);
    card.append(art, info);
    fragment.appendChild(card);
  });

  gallery.replaceChildren(fragment);
}

function updateGenerateButton() {
  if (!selectedTemplate) {
    generate.disabled = true;
    generate.textContent = "Choose a Template First";
  } else if (!photo.files.length) {
    generate.disabled = true;
    generate.textContent = "Upload Your Portrait";
  } else {
    generate.disabled = false;
    generate.textContent = "Continue to My Video AI Bot";
  }
}

photo.addEventListener("change", updateGenerateButton);

generate.addEventListener("click", () => {
  if (!selectedTemplate || !photo.files.length) return;

  statusText.textContent =
    "Template and photo selected. Telegram Bot connection is not configured yet.";
});

renderCategories();
renderGallery();
updateGenerateButton();

// My Video AI Premium Dashboard
document.body.id = "top";

document.getElementById("image-tool")?.addEventListener("click", () => {
  document.getElementById("upload-section").scrollIntoView({
    behavior: "auto"
  });
});

document.getElementById("text-tool")?.addEventListener("click", () => {
  statusText.textContent =
    "Text to Video: Connect your LTX Video backend to enable generation.";
  document.getElementById("upload-section").scrollIntoView({
    behavior: "auto"
  });
});

document.getElementById("outfit-tool")?.addEventListener("click", () => {
  statusText.textContent =
    "AI Outfit Changer: Feature is coming soon.";
  document.getElementById("upload-section").scrollIntoView({
    behavior: "auto"
  });
});

document.getElementById("history-tool")?.addEventListener("click", () => {
  statusText.textContent =
    "History: Telegram Bot connection is required.";
  document.getElementById("upload-section").scrollIntoView({
    behavior: "auto"
  });
});

document.getElementById("balance-tool")?.addEventListener("click", async () => {
  if (!tg?.initData) {
    statusText.textContent =
      "Telegram Login Required. Open My Video AI inside Telegram to view your live credits.";
    return;
  }

  statusText.textContent =
    "Live balance connection will be enabled after secure backend deployment.";
});

document.getElementById("profile-tool")?.addEventListener("click", () => {
  statusText.textContent =
    "Profile: Telegram account connection is required.";
});
