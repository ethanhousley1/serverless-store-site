const STORES = window.APP_CONFIG.stores;           // [{id, name}]
const params = new URLSearchParams(location.search);
const store = (params.get("store") || STORES[0].id).toLowerCase();

document.getElementById("store-nav").innerHTML = STORES
  .map(s => `<a href="?store=${s.id}" class="${s.id === store ? "active" : ""}">${s.name}</a>`).join("");

const fmt = new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" });
const stars = r => "★".repeat(Math.round(r)) + "☆".repeat(5 - Math.round(r));
const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

async function load() {
  const status = document.getElementById("status");
  try {
    const res = await fetch(`${window.APP_CONFIG.apiUrl}/items?store=${encodeURIComponent(store)}`);
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || res.statusText);
    const name = data.items[0].storeName;
    document.getElementById("store-title").textContent = name;
    document.title = name;
    document.getElementById("grid").innerHTML = data.items.map(i => `
      <article class="card">
        <img src="${esc(i.imageUrl)}" alt="${esc(i.name)}" loading="lazy">
        <div class="body">
          <h2>${esc(i.name)}</h2>
          ${i.description ? `<p>${esc(i.description)}</p>` : ""}
          <div class="meta"><span class="price">${fmt.format(i.price)}</span>
          ${i.rating ? `<span class="rating" title="${i.rating}/5">${stars(i.rating)}</span>` : ""}</div>
        </div>
      </article>`).join("");
    status.textContent = `${data.count} items`;
  } catch (e) {
    document.getElementById("store-title").textContent = "Store not found";
    status.textContent = e.message;
  }
}
load();
