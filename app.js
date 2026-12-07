(() => {
  'use strict';

  const DB_NAME = 'ai-eng-tracker';
  const KEY_RE = /^(d\d{1,3}:[0-9a-f]{8}(-\d+)?|day:\d{1,3})$/;
  const page = document.body.dataset.page;
  const checks = new Set();
  const notes = new Map();
  let db;

  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const status = (msg) => { const el = $('#status'); if (el) el.textContent = msg; };

  // ---------- IndexedDB (same database/stores/keys as before) ----------
  const wrap = (req) => new Promise((res, rej) => {
    req.onsuccess = () => res(req.result);
    req.onerror = () => rej(req.error);
  });
  const txDone = (tx) => new Promise((res, rej) => { tx.oncomplete = res; tx.onerror = () => rej(tx.error); });

  function openDb() {
    return new Promise((res, rej) => {
      const r = indexedDB.open(DB_NAME, 1);
      r.onupgradeneeded = () => {
        r.result.createObjectStore('checks', { keyPath: 'key' });
        r.result.createObjectStore('notes', { keyPath: 'day' });
      };
      r.onsuccess = () => res(r.result);
      r.onerror = () => rej(r.error);
    });
  }

  const store = (name, mode = 'readonly') => db.transaction(name, mode).objectStore(name);

  async function loadAll() {
    (await wrap(store('checks').getAll())).forEach((r) => checks.add(r.key));
    (await wrap(store('notes').getAll())).forEach((r) => notes.set(String(r.day), r.text));
  }

  function setChecks(keys, on) {
    const tx = db.transaction('checks', 'readwrite');
    const s = tx.objectStore('checks');
    keys.forEach((k) => {
      if (on) { checks.add(k); s.put({ key: k, ts: Date.now() }); }
      else { checks.delete(k); s.delete(k); }
    });
    return txDone(tx);
  }

  // ---------- landing page ----------
  function recalcIndex() {
    let daysDone = 0;
    let itemsDone = 0;
    let itemsTotal = 0;
    let next = null;

    $$('a.day').forEach((day) => {
      const keys = (day.dataset.keys || '').split(' ').filter(Boolean);
      const done = keys.filter((k) => checks.has(k)).length;
      const complete = keys.length > 0 && done === keys.length;
      day.classList.toggle('done', complete);
      $('.day-badge', day).textContent = day.dataset.mode === 'items'
        ? `${done}/${keys.length}`
        : (complete ? 'Done' : 'To do');
      if (complete) daysDone += 1;
      else if (!next) next = day;
      if (day.dataset.mode === 'items') { itemsDone += done; itemsTotal += keys.length; }
    });

    $$('.week').forEach((wk) => {
      const all = $$('a.day', wk).length;
      const ok = $$('a.day.done', wk).length;
      $('.wk-badge', wk).textContent = `${ok}/${all} days`;
      wk.classList.toggle('done', all > 0 && ok === all);
    });

    const total = Number($('#plan').dataset.totalDays) || 180;
    const pct = Math.round((daysDone / total) * 100);
    $('#overall').value = pct;
    $('#overall-text').textContent = `${pct}%`;
    $('#days-text').textContent = `${daysDone} / ${total} days`;
    $('#items-text').textContent = itemsTotal ? `· ${itemsDone}/${itemsTotal} checklist items (days with guides)` : '';

    const btn = $('#next');
    if (next) {
      btn.href = next.getAttribute('href');
      btn.textContent = `Continue: Day ${next.dataset.day}`;
    } else {
      btn.removeAttribute('href');
      btn.textContent = 'All days complete';
    }
    return next;
  }

  function initIndex() {
    const next = recalcIndex();
    if (next) next.closest('.week').open = true;

    $('#hide-done').addEventListener('change', (ev) => {
      document.body.classList.toggle('hide-done', ev.target.checked);
    });

    $('#export').addEventListener('click', () => {
      const data = {
        app: 'ai-eng-tracker',
        version: 1,
        exportedAt: new Date().toISOString(),
        checks: Array.from(checks),
        notes: Array.from(notes, ([day, text]) => ({ day, text })),
      };
      const a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' }));
      a.download = `ai-eng-progress-${new Date().toISOString().slice(0, 10)}.json`;
      a.click();
      URL.revokeObjectURL(a.href);
    });

    $('#import').addEventListener('change', async (ev) => {
      const file = ev.target.files[0];
      ev.target.value = '';
      if (!file) return;
      try {
        if (file.size > 2_000_000) throw new Error('file too large');
        const data = JSON.parse(await file.text());
        if (data.app !== 'ai-eng-tracker' || !Array.isArray(data.checks) || !Array.isArray(data.notes)) {
          throw new Error('not a tracker export');
        }
        const keys = data.checks.filter((k) => typeof k === 'string' && KEY_RE.test(k));
        const ns = data.notes.filter((n) => n && /^\d{1,3}$/.test(String(n.day))
          && typeof n.text === 'string' && n.text.length <= 10000);
        if (!confirm(`Replace current progress with ${keys.length} checked items and ${ns.length} notes?`)) return;

        await setChecks(Array.from(checks), false);
        await setChecks(keys, true);
        const tx = db.transaction('notes', 'readwrite');
        tx.objectStore('notes').clear();
        notes.clear();
        ns.forEach((n) => { notes.set(String(n.day), n.text); tx.objectStore('notes').put({ day: String(n.day), text: n.text }); });
        await txDone(tx);
        recalcIndex();
        status('Imported.');
      } catch (err) {
        status(`Import failed: ${err.message}`);
      }
    });
  }

  // ---------- day page ----------
  function recalcDay() {
    const inputs = $$('input[data-key]');
    const done = inputs.filter((i) => i.checked).length;
    const complete = inputs.length > 0 && done === inputs.length;
    document.body.classList.toggle('done', complete);
    $('#day-progress').textContent = $('#day-main').dataset.mode === 'items'
      ? `${done}/${inputs.length} items${complete ? ' · done' : ''}`
      : (complete ? 'Done' : 'To do');
  }

  function initDay() {
    $$('input[data-key]').forEach((i) => { i.checked = checks.has(i.dataset.key); });
    const ta = $('textarea[data-notes]');
    ta.value = notes.get(ta.dataset.notes) || '';
    recalcDay();

    document.addEventListener('change', async (ev) => {
      const t = ev.target;
      if (!t.matches('input[data-key]')) return;
      await setChecks([t.dataset.key], t.checked);
      recalcDay();
    });

    document.addEventListener('click', async (ev) => {
      const btn = ev.target.closest('button[data-action]');
      if (!btn) return;
      const inputs = $$('input[data-key]');
      const on = btn.dataset.action === 'all';
      await setChecks(inputs.map((i) => i.dataset.key), on);
      inputs.forEach((i) => { i.checked = on; });
      recalcDay();
    });

    let timer;
    ta.addEventListener('input', () => {
      clearTimeout(timer);
      timer = setTimeout(async () => {
        const day = ta.dataset.notes;
        const text = ta.value;
        if (text) { notes.set(day, text); await wrap(store('notes', 'readwrite').put({ day, text })); }
        else { notes.delete(day); await wrap(store('notes', 'readwrite').delete(day)); }
        status('Saved');
      }, 400);
    });
  }

  // ---------- init ----------
  (async () => {
    try {
      db = await openDb();
      await loadAll();
    } catch (err) {
      status('IndexedDB unavailable: progress will not be saved.');
      console.error(err);
      return;
    }
    if (page === 'index') initIndex();
    else if (page === 'day') initDay();
  })();
})();
