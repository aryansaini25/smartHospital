// ===== TOKEN HELPERS =====
const getToken   = () => localStorage.getItem('access');
const getRefresh = () => localStorage.getItem('refresh');
const getRole    = () => {
  const r = localStorage.getItem('role');
  if (r) return r;
  return localStorage.getItem('is_superuser') === 'true' ? 'admin' : null;
};
const getUser    = () => localStorage.getItem('username');

function setSession(data) {
  localStorage.setItem('access', data.access);
  localStorage.setItem('refresh', data.refresh);
}
function clearSession() {
  ['access','refresh','role','username','is_superuser'].forEach(k => localStorage.removeItem(k));
}


// ===== AUTH FETCH WITH AUTO-REFRESH =====
async function authFetch(url, options = {}) {
  const token = getToken();
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
  if (token) headers['Authorization'] = `Bearer ${token}`;

  let res = await fetch(url, { ...options, headers });

  // If 401, try refreshing the token once
  if (res.status === 401 && getRefresh()) {
    try {
      const refreshRes = await fetch('/api/token/refresh/', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ refresh: getRefresh() }),
      });
      if (refreshRes.ok) {
        const data = await refreshRes.json();
        localStorage.setItem('access', data.access);
        // Retry original request with new token
        headers['Authorization'] = `Bearer ${data.access}`;
        res = await fetch(url, { ...options, headers });
      } else {
        logout();
        return null;
      }
    } catch {
      logout();
      return null;
    }
  } else if (res.status === 401) {
    logout();
    return null;
  }

  return res;
}

// ===== LOGOUT =====
function logout() {
  clearSession();
  window.location.href = '/login/';
}

// ===== TOAST =====
function showToast(msg, type = 'info') {
  const container = document.getElementById('toast-container');
  if (!container) return;
  const icons = { success: 'fa-check-circle', error: 'fa-times-circle', info: 'fa-info-circle' };
  const el = document.createElement('div');
  el.className = `toast-msg ${type}`;
  el.innerHTML = `<i class="fas ${icons[type] || icons.info}"></i> ${msg}`;
  container.appendChild(el);
  setTimeout(() => el.remove(), 3500);
}

// ===== GUARD =====
function requireAuth() {
  if (!getToken()) { window.location.href = '/login/'; return false; }
  return true;
}

// ===== POPULATE USER UI =====
function populateTopbar() {
  const name = getUser() || 'User';
  const role = getRole() || '';
  const initials = name.substring(0, 2).toUpperCase();

  const el = document.getElementById('topbar-user-name');
  if (el) el.textContent = name;

  const av1 = document.getElementById('topbar-avatar');
  if (av1) av1.textContent = initials;

  const av2 = document.getElementById('sidebar-avatar');
  if (av2) av2.textContent = initials;

  const unEl = document.getElementById('sidebar-username');
  if (unEl) unEl.textContent = name;

  const roleEl = document.getElementById('sidebar-role');
  if (roleEl) roleEl.textContent = role;
}

// ===== TAB SYSTEM =====
function initTabs() {
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      const target = btn.dataset.tab;
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      document.querySelectorAll('.tab-pane').forEach(p => p.classList.remove('active'));
      btn.classList.add('active');
      const pane = document.getElementById(target);
      if (pane) pane.classList.add('active');
      // Sync sidebar active state
      document.querySelectorAll('.nav-item').forEach(n => {
        n.classList.toggle('active', n.dataset.tab === target);
      });
      // Load data for this tab
      if (typeof loadTabData === 'function') loadTabData(target);
    });
  });
}

// ===== SIDEBAR TOGGLE =====
function initSidebarToggle() {
  const btn = document.getElementById('sidebar-toggle');
  const sidebar = document.getElementById('sidebar');
  const main = document.getElementById('main-wrapper');
  if (!btn) return;
  btn.addEventListener('click', () => {
    sidebar.classList.toggle('collapsed');
    main.classList.toggle('expanded');
  });
}

// ===== FORMAT DATE =====
function formatDate(str) {
  if (!str) return '—';
  const d = new Date(str);
  return d.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

// ===== STATUS BADGE =====
function statusBadge(s) {
  return `<span class="badge badge-${s}">${s.charAt(0).toUpperCase()+s.slice(1)}</span>`;
}

// ===== MODAL HELPERS =====
function openModal(id)  { document.getElementById(id)?.classList.add('show'); }
function closeModal(id) { document.getElementById(id)?.classList.remove('show'); }

// ===== LOADING STATE =====
function setLoading(container, msg = 'Loading...') {
  container.innerHTML = `<div class="empty-state"><div class="spinner"></div><p>${msg}</p></div>`;
}
