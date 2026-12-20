/* ═══════════════════════════════════════
   Boon Coffee Distributor — Main JS
   shadcn edition
   ═══════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {

  /* ══════════════════════════════════════
     1. MOBILE SIDEBAR
  ══════════════════════════════════════ */
  const sidebar = document.getElementById('sidebar');

  const overlay = document.createElement('div');
  overlay.style.cssText = [
    'position:fixed', 'inset:0',
    'background:rgba(0,0,0,0.45)',
    'z-index:99', 'display:none',
    'backdrop-filter:blur(2px)',
    '-webkit-backdrop-filter:blur(2px)'
  ].join(';');
  overlay.addEventListener('click', closeSidebar);
  document.body.appendChild(overlay);

  window.toggleSidebar = function () {
    sidebar.classList.contains('open') ? closeSidebar() : openSidebar();
  };

  function openSidebar() {
    sidebar.classList.add('open');
    overlay.style.display = 'block';
    gsap.fromTo(overlay, { opacity: 0 }, { opacity: 1, duration: 0.2 });
  }

  function closeSidebar() {
    gsap.to(overlay, {
      opacity: 0, duration: 0.2,
      onComplete: () => { overlay.style.display = 'none'; }
    });
    sidebar.classList.remove('open');
  }

  /* ══════════════════════════════════════
     2. CONFIRM DELETE / DANGEROUS ACTIONS
  ══════════════════════════════════════ */
  document.querySelectorAll('[data-confirm]').forEach(el => {
    el.addEventListener('click', function (e) {
      if (!confirm(this.dataset.confirm || 'هل أنت متأكد؟')) {
        e.preventDefault();
        e.stopPropagation();
      }
    });
  });

  /* ══════════════════════════════════════
     3. AUTO TOTAL CALC (qty * price)
  ══════════════════════════════════════ */
  document.querySelectorAll('form').forEach(form => {
    const qty   = form.querySelector('[data-qty]');
    const price = form.querySelector('[data-price]');
    const total = form.querySelector('[data-total]');
    if (!qty || !price || !total) return;

    function recalc() {
      const q = parseFloat(qty.value)   || 0;
      const p = parseFloat(price.value) || 0;
      const v = q * p;
      total.textContent = v.toLocaleString('ar', { maximumFractionDigits: 2 });

      // pulse the total display
      gsap.fromTo(total,
        { color: 'var(--gold)' },
        { color: 'var(--fg)', duration: 0.6, ease: 'power1.out' }
      );
    }

    qty.addEventListener('input', recalc);
    price.addEventListener('input', recalc);
  });

  /* ══════════════════════════════════════
     4. INPUT FOCUS HIGHLIGHT
  ══════════════════════════════════════ */
  document.querySelectorAll('.input-shad, .select-shad, .textarea-shad').forEach(inp => {
    inp.addEventListener('focus', () => {
      gsap.to(inp, { scale: 1.002, duration: 0.15, ease: 'power1.out' });
    });
    inp.addEventListener('blur', () => {
      gsap.to(inp, { scale: 1, duration: 0.15 });
    });
  });

  /* ══════════════════════════════════════
     5. BUTTON RIPPLE
  ══════════════════════════════════════ */
  document.querySelectorAll('.btn-shad').forEach(btn => {
    btn.addEventListener('click', function (e) {
      const rect   = this.getBoundingClientRect();
      const size   = Math.max(rect.width, rect.height) * 1.6;
      const ripple = document.createElement('span');

      ripple.style.cssText = [
        `position:absolute`,
        `width:${size}px`, `height:${size}px`,
        `border-radius:50%`,
        `background:rgba(255,255,255,0.22)`,
        `top:${e.clientY - rect.top  - size / 2}px`,
        `left:${e.clientX - rect.left - size / 2}px`,
        `pointer-events:none`,
        `transform:scale(0)`
      ].join(';');

      this.style.position = 'relative';
      this.style.overflow = 'hidden';
      this.appendChild(ripple);

      gsap.to(ripple, {
        scale: 1, opacity: 0, duration: 0.5, ease: 'power2.out',
        onComplete: () => ripple.remove()
      });
    });
  });

  /* ══════════════════════════════════════
     6. TABLE SORT ON HEADER CLICK
  ══════════════════════════════════════ */
  document.querySelectorAll('.tbl.sortable thead th[data-col]').forEach(th => {
    th.style.cursor = 'pointer';
    th.title = 'اضغط للترتيب';

    th.addEventListener('click', function () {
      const table = this.closest('table');
      const col   = parseInt(this.dataset.col);
      const asc   = this.dataset.asc !== 'true';
      this.dataset.asc = String(asc);

      // reset all headers
      table.querySelectorAll('thead th').forEach(h => {
        h.textContent = h.textContent.replace(/ [↑↓]$/, '');
        delete h.dataset.asc;
      });
      this.dataset.asc  = String(asc);
      this.textContent += asc ? ' ↑' : ' ↓';

      const tbody = table.querySelector('tbody');
      const rows  = Array.from(tbody.querySelectorAll('tr'));

      rows.sort((a, b) => {
        const aRaw = a.cells[col]?.textContent.trim().replace(/,/g, '') || '';
        const bRaw = b.cells[col]?.textContent.trim().replace(/,/g, '') || '';
        const aNum = parseFloat(aRaw);
        const bNum = parseFloat(bRaw);

        if (!isNaN(aNum) && !isNaN(bNum)) return asc ? aNum - bNum : bNum - aNum;
        return asc
          ? aRaw.localeCompare(bRaw, 'ar')
          : bRaw.localeCompare(aRaw, 'ar');
      });

      rows.forEach(r => tbody.appendChild(r));

      gsap.from(rows, { opacity: 0.4, y: 4, stagger: 0.025, duration: 0.2, ease: 'power1.out' });
    });
  });

  /* ══════════════════════════════════════
     7. ACTIVE NAV LINK (safety net)
  ══════════════════════════════════════ */
  const path = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(link => {
    if (link.getAttribute('href') === path) link.classList.add('active');
  });

  /* ══════════════════════════════════════
     8. TOPBAR SHADOW ON SCROLL
  ══════════════════════════════════════ */
  const topbar = document.querySelector('.topbar');
  if (topbar) {
    window.addEventListener('scroll', () => {
      topbar.style.boxShadow = window.scrollY > 6
        ? '0 1px 8px 0 rgb(0 0 0 / 0.08)'
        : 'none';
    }, { passive: true });
  }

  /* ══════════════════════════════════════
     9. FORM DIRTY WARNING
  ══════════════════════════════════════ */
  let dirty = false;
  document.querySelectorAll('form input, form select, form textarea')
    .forEach(el => el.addEventListener('change', () => { dirty = true; }));
  document.querySelectorAll('form')
    .forEach(f => f.addEventListener('submit', () => { dirty = false; }));
  window.addEventListener('beforeunload', e => {
    if (dirty) { e.preventDefault(); e.returnValue = ''; }
  });

  /* ══════════════════════════════════════
     10. KEYBOARD SHORTCUTS
  ══════════════════════════════════════ */
  document.addEventListener('keydown', e => {
    if (e.altKey && e.key === 'n') { e.preventDefault(); window.location.href = '/sales/new'; }
    if (e.altKey && e.key === 'h') { e.preventDefault(); window.location.href = '/'; }
    if (e.altKey && e.key === 'f') { e.preventDefault(); window.location.href = '/factory/orders/new'; }
  });

  /* ══════════════════════════════════════
     11. GSAP TABLE ROW ENTRANCE
  ══════════════════════════════════════ */
  const rows = document.querySelectorAll('.tbl tbody tr');
  if (rows.length) {
    gsap.from(rows, {
      opacity: 0,
      x: 6,
      stagger: 0.03,
      duration: 0.22,
      delay: 0.18,
      ease: 'power1.out'
    });
  }

  /* ══════════════════════════════════════
     12. PROGRESS BAR ANIMATE ON LOAD
  ══════════════════════════════════════ */
  document.querySelectorAll('.progress-bar-fill[data-pct]').forEach(bar => {
    const pct = parseFloat(bar.dataset.pct) || 0;
    bar.style.width = '0%';
    gsap.to(bar, { width: pct + '%', duration: 0.9, ease: 'power2.out', delay: 0.3 });
  });

  /* ══════════════════════════════════════
     13. STAT CARD HOVER TILT (subtle)
  ══════════════════════════════════════ */
  document.querySelectorAll('.stat-card').forEach(card => {
    card.addEventListener('mouseenter', () => {
      gsap.to(card, { y: -2, boxShadow: 'var(--shadow-md)', duration: 0.2, ease: 'power2.out' });
    });
    card.addEventListener('mouseleave', () => {
      gsap.to(card, { y: 0, boxShadow: 'var(--shadow-sm)', duration: 0.2 });
    });
  });

  /* ══════════════════════════════════════
     14. AUTO-DISMISS FLASH (extra safety)
  ══════════════════════════════════════ */
  document.querySelectorAll('[data-flash]').forEach(el => {
    setTimeout(() => {
      gsap.to(el, {
        opacity: 0, x: -12, duration: 0.25,
        onComplete: () => el.remove()
      });
    }, 3800);
  });

  /* ══════════════════════════════════════
     15. GLOBAL HELPERS
  ══════════════════════════════════════ */
  window.formatMoney = (val, decimals = 0) =>
    parseFloat(val).toLocaleString('ar', {
      minimumFractionDigits: decimals,
      maximumFractionDigits: decimals
    });

  window.copyToClipboard = text => {
    navigator.clipboard?.writeText(text).then(() => {
      showToast('تم النسخ ✓', 'success');
    });
  };

  /* ── Mini toast helper (non-flash) ── */
  window.showToast = function (msg, type = 'success') {
    const stack = document.querySelector('.flash-stack');
    if (!stack) return;
    const item = document.createElement('div');
    item.className = `flash-item ${type}`;
    item.innerHTML = `<i class="ri-${type === 'success' ? 'checkbox-circle-fill' : 'error-warning-fill'}"></i><span>${msg}</span>`;
    stack.appendChild(item);
    setTimeout(() => {
      gsap.to(item, { opacity: 0, x: -10, duration: 0.25, onComplete: () => item.remove() });
    }, 3000);
  };

  /* ══════════════════════════════════════
     16. NUMBER INPUT — blur flash
  ══════════════════════════════════════ */
  document.querySelectorAll('input[type=number]').forEach(inp => {
    inp.addEventListener('blur', function () {
      if (this.value && !isNaN(this.value)) {
        gsap.fromTo(this,
          { borderColor: 'var(--gold)' },
          { borderColor: 'var(--border)', duration: 0.6, ease: 'power1.out' }
        );
      }
    });
  });

  /* ══════════════════════════════════════
     CONSOLE SIGNATURE
  ══════════════════════════════════════ */
  console.log('%c☕ قهوة اليمن', 'color:#b5813a;font-size:1.1rem;font-weight:bold;');
  console.log('%cنظام الموزع — shadcn edition', 'color:#71717a;font-size:0.85rem;');
});