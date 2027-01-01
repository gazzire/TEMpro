// Roda o script da pagina duas vezes, como quem recarrega, com o mesmo localStorage.
const fs = require('fs'), vm = require('vm'), assert = require('assert');
const src = fs.readFileSync(__dirname + '/../tempo.py', 'utf8').replace(/\r/g, '');
const js = src.split('<script>\n').pop().split('</script>')[0];
const store = {};
function abrir() {
  const els = {};
  const el = () => ({ value: '', textContent: '', innerHTML: '', addEventListener() {} });
  const ctx = {
    document: { getElementById: i => els[i] || (els[i] = el()), querySelector: el },
    localStorage: {
      getItem: k => (k in store ? store[k] : null),
      setItem: (k, v) => { store[k] = String(v); },
      removeItem: k => { delete store[k]; },
    },
    setInterval: f => { ctx.tick = f; return 1; }, clearInterval() {}, alert() {},
    fetch: async () => ({ json: async () => [] }),
  };
  vm.createContext(ctx);
  vm.runInContext(js, ctx);
  ctx.el = i => ctx.document.getElementById(i);
  return ctx;
}
(async () => {
  const a = abrir();
  a.el('client').value = 'Ana'; a.el('rate').value = '200';
  a.toggle(); a.toggleFlag();
  const salvo = JSON.parse(store['tempro-running']);
  salvo.started -= 3600000; store['tempro-running'] = JSON.stringify(salvo);
  const b = abrir();
  b.tick();
  assert.strictEqual(b.el('client').value, 'Ana');
  assert.strictEqual(b.el('flag').textContent, 'Flag 2 (+50%)');
  assert.strictEqual(b.el('fare').textContent, 'R$ 300,00');
  await b.finish();
  assert.ok(!('tempro-running' in store), 'relogio nao foi limpo ao salvar');
  // pausado continua pausado depois de recarregar
  const c = abrir();
  c.el('rate').value = '100';
  c.toggle(); c.togglePause();
  const p = JSON.parse(store['tempro-running']);
  p.started -= 7200000; p.pausedAt -= 3600000; store['tempro-running'] = JSON.stringify(p);
  const d = abrir();
  d.tick();
  assert.strictEqual(d.el('pause').textContent, 'Resume');
  assert.strictEqual(d.el('fare').textContent, 'R$ 100,00');
  await d.finish();
  assert.strictEqual(d.el('pause').textContent, 'Pause');
})();
