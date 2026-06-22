/* ── SmartReco AI — Frontend Application ─────────────────────────────────── */
'use strict';

// ── State ────────────────────────────────────────────────────────────────────
const State = {
  currentUser: null,
  cart: JSON.parse(localStorage.getItem('sr_cart') || '[]'),
  wishlist: new Set(JSON.parse(localStorage.getItem('sr_wish') || '[]')),
  currentCategory: '',
  recMode: 'hybrid',
  allCategories: [],
};

// ── API ──────────────────────────────────────────────────────────────────────
const API = {
  base: '',
  async get(path) {
    const r = await fetch(this.base + path);
    if (!r.ok) throw new Error(`API error ${r.status}: ${path}`);
    return r.json();
  },
  async post(path, body) {
    const r = await fetch(this.base + path, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });
    return r.json();
  },
};

// ── Helpers ───────────────────────────────────────────────────────────────────
function stars(rating) {
  const full = Math.floor(rating);
  const half = rating % 1 >= 0.5 ? 1 : 0;
  const empty = 5 - full - half;
  return '★'.repeat(full) + (half ? '½' : '') + '☆'.repeat(empty);
}

function fmt(price) {
  return price != null ? '$' + Number(price).toFixed(2) : '';
}

function emoji(imgType) {
  const map = {
    laptop:'💻', headphones:'🎧', tv:'📺', keyboard:'⌨️', hub:'🔌',
    charger:'🔋', ssd:'💾', webcam:'📷', mouse:'🖱️', speaker:'🔊',
    book:'📚', coffee:'☕', purifier:'💨', instapot:'🍲', vacuum:'🤖',
    desk:'🖥️', lights:'💡', blender:'🥤', cookware:'🍳',
    dumbbell:'🏋️', yoga:'🧘', tracker:'⌚', bands:'🤸', foam:'🧴',
    treadmill:'🏃', pullup:'💪', serum:'✨', toothbrush:'🦷',
    sunscreen:'☀️', hairdryer:'💅', vitamins:'💊', moisturizer:'🌿',
    controller:'🎮', gchair:'🪑', monitor:'🖥️', gheadset:'🎧',
    mousepad:'🖱️', capture:'📹',
  };
  return map[imgType] || '📦';
}

function badgeHTML(p) {
  const badges = [];
  if (p.prime) badges.push('<span class="badge badge-prime">Prime</span>');
  if (p.discount > 0) badges.push(`<span class="badge badge-discount">-${p.discount}%</span>`);
  (p.tags || []).forEach(t => {
    if (t === 'bestseller') badges.push('<span class="badge badge-bestseller">Best Seller</span>');
    else if (t === 'new') badges.push('<span class="badge badge-new">New</span>');
    else if (t === 'trending') badges.push('<span class="badge badge-trending">Trending</span>');
    else if (t === 'deal') badges.push('<span class="badge badge-deal">Deal</span>');
  });
  return badges.join('');
}

function saveCart() {
  localStorage.setItem('sr_cart', JSON.stringify(State.cart));
}
function saveWish() {
  localStorage.setItem('sr_wish', JSON.stringify([...State.wishlist]));
}

// ── Toast ─────────────────────────────────────────────────────────────────────
function toast(msg, type = 'success', icon = null) {
  const wrap = document.getElementById('toastWrap');
  const icons = { success: '✅', error: '❌', info: 'ℹ️', cart: '🛒' };
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  el.innerHTML = `<span class="toast-icon">${icon || icons[type] || '💬'}</span><span>${msg}</span>`;
  wrap.prepend(el);
  setTimeout(() => el.remove(), 3000);
}

// ── Cart ──────────────────────────────────────────────────────────────────────
function cartCount() {
  return State.cart.reduce((s, i) => s + i.qty, 0);
}

function updateCartBadge() {
  document.getElementById('cartBadge').textContent = cartCount();
}

function addToCart(product) {
  const existing = State.cart.find(i => i.id === product.id);
  if (existing) {
    existing.qty += 1;
  } else {
    State.cart.push({ ...product, qty: 1 });
  }
  saveCart();
  updateCartBadge();
  toast(`Added <strong>${product.name}</strong> to cart`, 'success', '🛒');
  API.post('/api/interact', { user_id: State.currentUser?.id, product_id: product.id, type: 'cart' });
}

function removeFromCart(productId) {
  State.cart = State.cart.filter(i => i.id !== productId);
  saveCart();
  updateCartBadge();
  renderCartDrawer();
}

function changeQty(productId, delta) {
  const item = State.cart.find(i => i.id === productId);
  if (!item) return;
  item.qty = Math.max(1, item.qty + delta);
  saveCart();
  renderCartDrawer();
}

function renderCartDrawer() {
  const body = document.getElementById('cartItems');
  const footer = document.getElementById('cartFooter');
  if (State.cart.length === 0) {
    body.innerHTML = '<div class="empty-state">🛒 Your cart is empty</div>';
    footer.style.display = 'none';
    return;
  }
  footer.style.display = 'block';
  const total = State.cart.reduce((s, i) => s + i.price * i.qty, 0);
  document.getElementById('cartTotal').textContent = fmt(total);
  body.innerHTML = State.cart.map(item => `
    <div class="cart-item">
      <div class="cart-item-img">${emoji(item.img_type)}</div>
      <div class="cart-item-info">
        <div class="cart-item-name">${item.name}</div>
        <div class="cart-item-price">${fmt(item.price)}</div>
        <div class="cart-item-qty">
          <button class="qty-btn" onclick="changeQty(${item.id},-1)">−</button>
          <span class="qty-num">${item.qty}</span>
          <button class="qty-btn" onclick="changeQty(${item.id},1)">+</button>
        </div>
      </div>
      <button class="cart-item-remove" onclick="removeFromCart(${item.id})" title="Remove">✕</button>
    </div>
  `).join('');
}

// ── Product Card HTML ─────────────────────────────────────────────────────────
function productCardHTML(p, mini = false) {
  if (!p) return '';
  const wished = State.wishlist.has(p.id);
  if (mini) {
    return `
      <div class="mini-card" onclick="openProduct(${p.id})">
        <div class="mini-card-img">${emoji(p.img_type)}</div>
        <div class="mini-card-name">${p.name}</div>
        <div class="mini-card-price">${fmt(p.price)}</div>
      </div>`;
  }
  return `
    <div class="product-card" data-id="${p.id}">
      ${!p.in_stock ? '<div class="out-of-stock-overlay">Out of Stock</div>' : ''}
      <div class="card-img" onclick="openProduct(${p.id})">
        <div class="card-badges">${badgeHTML(p)}</div>
        <span>${emoji(p.img_type)}</span>
      </div>
      <div class="card-body" onclick="openProduct(${p.id})">
        <div class="card-cat">${p.category_icon || ''} ${p.category}</div>
        <div class="card-name">${p.name}</div>
        <div class="card-brand">${p.brand}</div>
        <div class="card-rating">
          <span class="stars">${stars(p.rating)}</span>
          <span class="rating-num">${p.rating}</span>
          <span class="review-count">(${(p.review_count || 0).toLocaleString()})</span>
        </div>
        <div class="card-price-row">
          <span class="card-price">${fmt(p.price)}</span>
          ${p.discount > 0 ? `<span class="card-original">${fmt(p.original_price)}</span><span class="card-discount-pct">-${p.discount}%</span>` : ''}
        </div>
      </div>
      <div class="card-actions">
        <button class="btn-cart" onclick="event.stopPropagation();addToCart(${JSON.stringify(p).replace(/"/g, '&quot;')})" ${!p.in_stock ? 'disabled style="opacity:.5;cursor:not-allowed"' : ''}>
          Add to Cart
        </button>
        <button class="btn-wishlist" onclick="event.stopPropagation();toggleWishlist(${p.id},this)" title="${wished ? 'Remove from wishlist' : 'Add to wishlist'}">
          ${wished ? '❤️' : '🤍'}
        </button>
      </div>
    </div>`;
}

function renderGrid(containerId, products, mini = false) {
  const el = document.getElementById(containerId);
  if (!el) return;
  if (!products || products.length === 0) {
    el.innerHTML = '<div class="empty-state">No products found</div>';
    return;
  }
  el.innerHTML = products.map(p => productCardHTML(p, mini)).join('');
}

function showSkeletons(containerId, n = 8) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = Array(n).fill('<div class="skeleton-card"></div>').join('');
}

// ── Wishlist ──────────────────────────────────────────────────────────────────
function toggleWishlist(productId, btn) {
  if (State.wishlist.has(productId)) {
    State.wishlist.delete(productId);
    if (btn) btn.textContent = '🤍';
    toast('Removed from wishlist', 'info', '🤍');
  } else {
    State.wishlist.add(productId);
    if (btn) btn.textContent = '❤️';
    toast('Added to wishlist', 'info', '❤️');
  }
  saveWish();
}

// ── Product Modal ─────────────────────────────────────────────────────────────
async function openProduct(productId) {
  const overlay = document.getElementById('modalOverlay');
  const body = document.getElementById('modalBody');
  overlay.classList.remove('hidden');
  body.innerHTML = '<div class="loading-spinner"><div class="spinner"></div> Loading product…</div>';

  try {
    const [p, similar, boughtTogether] = await Promise.all([
      API.get(`/api/products/${productId}`),
      API.get(`/api/products/${productId}/similar?n=6`),
      API.get(`/api/products/${productId}/bought-together`),
    ]);

    const wished = State.wishlist.has(p.id);
    const savings = p.discount > 0 ? fmt(p.original_price - p.price) : null;

    body.innerHTML = `
      <div class="modal-product">
        <div class="modal-img">${emoji(p.img_type)}</div>
        <div class="modal-info">
          <div class="modal-cat">${p.category_icon || ''} ${p.category}</div>
          <div class="modal-name">${p.name}</div>
          <div class="modal-brand">by ${p.brand}</div>
          <div class="modal-rating">
            <span class="stars">${stars(p.rating)}</span>
            <span class="rating-num" style="color:var(--text2);font-weight:600">${p.rating}</span>
            <span style="color:var(--text3);font-size:12px">${(p.review_count || 0).toLocaleString()} reviews</span>
          </div>
          <div class="modal-price-block">
            <span class="modal-price">${fmt(p.price)}</span>
            ${p.discount > 0 ? `<span class="modal-original">${fmt(p.original_price)}</span><span class="modal-save">You save ${savings} (${p.discount}%)</span>` : ''}
          </div>
          <div class="modal-meta">
            ${p.prime ? '<span class="meta-tag prime">⚡ Prime</span>' : ''}
            <span class="meta-tag">${p.in_stock ? '✅ In Stock' : '❌ Out of Stock'}</span>
            ${(p.tags || []).map(t => `<span class="meta-tag">${t}</span>`).join('')}
          </div>
          <div class="modal-actions">
            <button class="btn-modal-cart" onclick="addToCart(${JSON.stringify(p).replace(/"/g, '&quot;')})" ${!p.in_stock ? 'disabled style="opacity:.5"' : ''}>
              🛒 Add to Cart
            </button>
            <button class="btn-modal-wish" id="modalWishBtn" onclick="toggleWishlist(${p.id}, this)">
              ${wished ? '❤️' : '🤍'}
            </button>
          </div>
        </div>
      </div>

      ${similar.products?.length ? `
      <div class="modal-section">
        <div class="modal-section-title">🔗 Similar Products</div>
        <div class="modal-rec-grid">
          ${similar.products.map(q => productCardHTML(q, true)).join('')}
        </div>
      </div>` : ''}

      ${boughtTogether.products?.length ? `
      <div class="modal-section">
        <div class="modal-section-title">🛍️ Frequently Bought Together</div>
        <div class="modal-rec-grid">
          ${boughtTogether.products.map(q => productCardHTML(q, true)).join('')}
        </div>
      </div>` : ''}
    `;

    API.post('/api/interact', { user_id: State.currentUser?.id, product_id: productId, type: 'view' });
  } catch (e) {
    body.innerHTML = `<div class="empty-state">Failed to load product. Please try again.</div>`;
    console.error(e);
  }
}

function closeModal() {
  document.getElementById('modalOverlay').classList.add('hidden');
}

// ── User Picker ───────────────────────────────────────────────────────────────
async function openUserModal() {
  document.getElementById('userModalOverlay').classList.remove('hidden');
  const list = document.getElementById('userList');
  list.innerHTML = '<div class="loading-spinner"><div class="spinner"></div> Loading users…</div>';
  try {
    const data = await API.get('/api/users');
    const personaEmoji = {
      tech_enthusiast: '💻', bookworm: '📚', fitness_buff: '🏋️',
      home_maker: '🏠', casual_gamer: '🎮',
    };
    list.innerHTML = data.users.map(u => `
      <div class="user-item ${State.currentUser?.id === u.id ? 'active' : ''}" onclick="selectUser(${u.id})">
        <div class="user-avatar">${u.name[0]}</div>
        <div class="user-info">
          <div class="user-name">${u.name}</div>
          <div class="user-persona">${personaEmoji[u.persona] || '👤'} ${u.persona.replace(/_/g,' ')}</div>
        </div>
        <div class="user-orders">${u.orders} orders</div>
      </div>
    `).join('');
  } catch(e) {
    list.innerHTML = '<div class="empty-state">Failed to load users</div>';
  }
}

async function selectUser(userId) {
  document.getElementById('userModalOverlay').classList.add('hidden');
  try {
    const u = await API.get(`/api/users/${userId}`);
    State.currentUser = u;
    document.getElementById('navUserName').textContent = u.name.split(' ')[0];
    toast(`Welcome, ${u.name}! Loading your recommendations…`, 'success', '🎯');
    loadPersonalisedRecs();
    document.getElementById('personalSection').classList.remove('hidden');
  } catch(e) {
    toast('Failed to load user profile', 'error');
  }
}

// ── Recommendation Loader ────────────────────────────────────────────────────
async function loadPersonalisedRecs() {
  if (!State.currentUser) return;
  const grid = document.getElementById('personalGrid');
  const nameEl = document.getElementById('pickedForName');
  nameEl.textContent = State.currentUser.name.split(' ')[0];
  showSkeletons('personalGrid', 12);
  try {
    const data = await API.get(`/api/recommendations/${State.currentUser.id}?mode=${State.recMode}&n=12`);
    renderGrid('personalGrid', data.products);
  } catch(e) {
    grid.innerHTML = '<div class="empty-state">Could not load recommendations</div>';
  }
}

async function loadTrending() {
  showSkeletons('trendingGrid', 12);
  try {
    const data = await API.get('/api/products/trending?n=12');
    renderGrid('trendingGrid', data.products);
    document.getElementById('heroStats').textContent = data.products.length || 55;
  } catch(e) {
    document.getElementById('trendingGrid').innerHTML = '<div class="empty-state">Could not load trending products</div>';
  }
}

async function loadCategory(cat) {
  State.currentCategory = cat;
  const section = document.getElementById('categorySection');
  const title = document.getElementById('catSectionTitle');

  if (!cat) {
    section.classList.add('hidden');
    document.getElementById('trendingSection').classList.remove('hidden');
    return;
  }

  document.getElementById('trendingSection').classList.add('hidden');
  section.classList.remove('hidden');
  const catData = State.allCategories.find(c => c.category === cat);
  title.textContent = `${catData?.category_icon || '📦'} ${cat}`;
  showSkeletons('categoryGrid', 12);
  try {
    const data = await API.get(`/api/products/category/${encodeURIComponent(cat)}?n=12`);
    renderGrid('categoryGrid', data.products);
  } catch(e) {
    document.getElementById('categoryGrid').innerHTML = '<div class="empty-state">Could not load category</div>';
  }
}

async function loadCategories() {
  try {
    const data = await API.get('/api/categories');
    State.allCategories = data.categories;
    const bar = document.getElementById('catBar');
    const searchCat = document.getElementById('searchCatFilter');
    data.categories.forEach(c => {
      // Cat pill
      const pill = document.createElement('button');
      pill.className = 'cat-pill';
      pill.dataset.cat = c.category;
      pill.textContent = `${c.category_icon} ${c.category}`;
      pill.onclick = () => {
        document.querySelectorAll('.cat-pill').forEach(p => p.classList.remove('active'));
        pill.classList.add('active');
        loadCategory(c.category);
        document.getElementById('searchSection').classList.add('hidden');
      };
      bar.appendChild(pill);
      // Search dropdown option
      const opt = document.createElement('option');
      opt.value = c.category;
      opt.textContent = c.category;
      searchCat.appendChild(opt);
    });
  } catch(e) {
    console.error('Failed to load categories', e);
  }
}

async function loadStats() {
  try {
    const data = await API.get('/api/stats');
    document.getElementById('mlStatInteractions').textContent =
      (data.total_interactions || 0).toLocaleString();
  } catch(e) {}
}

// ── Search ────────────────────────────────────────────────────────────────────
async function doSearch(query) {
  query = query.trim();
  if (!query) return;

  // Show search section
  document.getElementById('trendingSection').classList.add('hidden');
  document.getElementById('categorySection').classList.add('hidden');
  document.getElementById('personalSection').classList.add('hidden');
  const section = document.getElementById('searchSection');
  section.classList.remove('hidden');
  document.getElementById('searchQuery').textContent = `"${query}"`;

  showSkeletons('searchGrid', 12);

  const catFilter = document.getElementById('searchCatFilter').value;
  const url = `/api/products/search?q=${encodeURIComponent(query)}`;

  try {
    const data = await API.get(url);
    let products = data.products || [];
    if (catFilter) products = products.filter(p => p.category === catFilter);
    renderGrid('searchGrid', products);
    if (products.length === 0) {
      document.getElementById('searchGrid').innerHTML =
        `<div class="empty-state">No results for "${query}"</div>`;
    }
  } catch(e) {
    document.getElementById('searchGrid').innerHTML = '<div class="empty-state">Search failed</div>';
  }
}

// ── Event Wiring ──────────────────────────────────────────────────────────────
function wire() {
  // Search
  const searchInput = document.getElementById('searchInput');
  const searchBtn = document.getElementById('searchBtn');
  searchBtn.addEventListener('click', () => doSearch(searchInput.value));
  searchInput.addEventListener('keydown', e => { if (e.key === 'Enter') doSearch(searchInput.value); });

  // Close search → reset to homepage
  searchInput.addEventListener('input', e => {
    if (!e.target.value.trim()) {
      document.getElementById('searchSection').classList.add('hidden');
      document.getElementById('trendingSection').classList.remove('hidden');
      if (State.currentUser) document.getElementById('personalSection').classList.remove('hidden');
      if (State.currentCategory) {
        document.getElementById('categorySection').classList.remove('hidden');
        document.getElementById('trendingSection').classList.add('hidden');
      }
    }
  });

  // Modal
  document.getElementById('modalClose').addEventListener('click', closeModal);
  document.getElementById('modalOverlay').addEventListener('click', e => {
    if (e.target === document.getElementById('modalOverlay')) closeModal();
  });

  // User modal
  document.getElementById('userBtn').addEventListener('click', openUserModal);
  document.getElementById('userModalClose').addEventListener('click', () =>
    document.getElementById('userModalOverlay').classList.add('hidden'));
  document.getElementById('userModalOverlay').addEventListener('click', e => {
    if (e.target === document.getElementById('userModalOverlay'))
      document.getElementById('userModalOverlay').classList.add('hidden');
  });

  // Cart drawer
  document.getElementById('cartBtn').addEventListener('click', () => {
    document.getElementById('drawerOverlay').classList.remove('hidden');
    renderCartDrawer();
  });
  document.getElementById('drawerClose').addEventListener('click', () =>
    document.getElementById('drawerOverlay').classList.add('hidden'));
  document.getElementById('drawerOverlay').addEventListener('click', e => {
    if (e.target === document.getElementById('drawerOverlay'))
      document.getElementById('drawerOverlay').classList.add('hidden');
  });

  // Rec mode tabs
  document.querySelectorAll('.rtab').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.rtab').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      State.recMode = btn.dataset.mode;
      loadPersonalisedRecs();
    });
  });

  // Hero CTA
  document.getElementById('heroShopBtn').addEventListener('click', () => {
    if (!State.currentUser) {
      openUserModal();
    } else {
      document.getElementById('personalSection').scrollIntoView({ behavior: 'smooth' });
    }
  });
  document.getElementById('heroExploreBtn').addEventListener('click', () => {
    document.getElementById('trendingSection').scrollIntoView({ behavior: 'smooth' });
  });

  // All category pill (reset)
  document.querySelector('.cat-pill[data-cat=""]').addEventListener('click', () => {
    document.querySelectorAll('.cat-pill').forEach(p => p.classList.remove('active'));
    document.querySelector('.cat-pill[data-cat=""]').classList.add('active');
    loadCategory('');
    document.getElementById('searchSection').classList.add('hidden');
    if (State.currentUser) document.getElementById('personalSection').classList.remove('hidden');
  });

  // Keyboard: Escape closes modals
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      closeModal();
      document.getElementById('userModalOverlay').classList.add('hidden');
      document.getElementById('drawerOverlay').classList.add('hidden');
    }
  });
}

// ── Init ──────────────────────────────────────────────────────────────────────
async function init() {
  updateCartBadge();
  wire();
  await Promise.all([loadCategories(), loadStats()]);
  await loadTrending();
}

document.addEventListener('DOMContentLoaded', init);
