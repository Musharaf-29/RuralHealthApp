/* ─── RuralHealth Access — app.js ─────────────────────────────────────────── */

document.addEventListener('DOMContentLoaded', () => {

  // ── Offline Detection ──────────────────────────────────────────────────── //
  const indicator = document.getElementById('offlineIndicator');

  function updateOnlineStatus() {
    if (!navigator.onLine) {
      indicator?.classList.remove('d-none');
      showOfflineBanner();
    } else {
      indicator?.classList.add('d-none');
      removeOfflineBanner();
    }
  }

  window.addEventListener('online',  updateOnlineStatus);
  window.addEventListener('offline', updateOnlineStatus);
  updateOnlineStatus();

  function showOfflineBanner() {
    if (document.getElementById('offlineBannerGlobal')) return;
    const banner = document.createElement('div');
    banner.id = 'offlineBannerGlobal';
    banner.innerHTML = `
      <div style="background:#fef3c7;border-bottom:1px solid #fde68a;padding:.5rem 1rem;text-align:center;font-size:.85rem;font-weight:500;color:#92400e;">
        <i class="bi bi-wifi-off me-2"></i>You are offline. Showing cached data where available.
        <button onclick="this.closest('#offlineBannerGlobal').remove()" style="background:none;border:none;color:#92400e;float:right;cursor:pointer;font-size:1rem">&times;</button>
      </div>`;
    document.body.insertBefore(banner, document.body.firstChild);
  }

  function removeOfflineBanner() {
    document.getElementById('offlineBannerGlobal')?.remove();
  }

  // ── Cache Doctors via API ──────────────────────────────────────────────── //
  if (navigator.onLine) {
    fetch('/api/doctors')
      .then(r => r.json())
      .then(data => {
        try {
          localStorage.setItem('rha_doctors_cache', JSON.stringify(data));
          localStorage.setItem('rha_cache_time', Date.now().toString());
        } catch(e) {}
      })
      .catch(() => {});
  }

  // ── Auto-dismiss flash messages ─────────────────────────────────────────── //
  const alerts = document.querySelectorAll('.flash-alert');
  alerts.forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      bsAlert?.close();
    }, 5000);
  });

  // ── Animate stat numbers ─────────────────────────────────────────────────── //
  const statNums = document.querySelectorAll('.stat-num, .dash-stat-num, .admin-stat-num');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const el    = entry.target;
        const text  = el.textContent;
        const match = text.match(/(\d+)/);
        if (!match) return;
        const target = parseInt(match[1]);
        const suffix = text.replace(/[\d]/g, '');
        let start = 0;
        const duration = 1200;
        const step = Math.ceil(target / (duration / 16));
        const timer = setInterval(() => {
          start = Math.min(start + step, target);
          el.textContent = start + suffix;
          if (start >= target) clearInterval(timer);
        }, 16);
        observer.unobserve(el);
      }
    });
  }, { threshold: 0.5 });

  statNums.forEach(el => observer.observe(el));

  // ── Doctor cards: save to "recently viewed" ─────────────────────────────── //
  document.querySelectorAll('.doctor-card').forEach(card => {
    card.addEventListener('click', () => {
      const id = card.dataset.docId;
      if (!id) return;
      try {
        let viewed = JSON.parse(localStorage.getItem('rha_recently_viewed') || '[]');
        viewed = viewed.filter(v => v !== id);
        viewed.unshift(id);
        viewed = viewed.slice(0, 10);
        localStorage.setItem('rha_recently_viewed', JSON.stringify(viewed));
      } catch(e) {}
    });
  });

  // ── Form double-submit prevention ──────────────────────────────────────── //
  document.querySelectorAll('form').forEach(form => {
    form.addEventListener('submit', function() {
      const btn = this.querySelector('[type="submit"]');
      if (btn && !btn.disabled) {
        setTimeout(() => {
          btn.disabled = true;
          const orig = btn.innerHTML;
          btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing…';
          setTimeout(() => { btn.disabled = false; btn.innerHTML = orig; }, 8000);
        }, 0);
      }
    });
  });

  // ── Smooth scroll for anchor links ─────────────────────────────────────── //
  document.querySelectorAll('a[href^="#"]').forEach(a => {
    a.addEventListener('click', e => {
      const target = document.querySelector(a.getAttribute('href'));
      if (target) { e.preventDefault(); target.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
    });
  });

  // ── Active nav link highlight ─────────────────────────────────────────── //
  const currentPath = window.location.pathname;
  document.querySelectorAll('.rha-navbar .nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) link.classList.add('active');
  });

});