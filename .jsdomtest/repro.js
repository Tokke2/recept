const fs = require('fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('../recept/bakning/proteinsockerkaka.html', 'utf8');
let js = fs.readFileSync('../assets/recept.js', 'utf8');
// avslöja det sväljda felet i ?kock=1-autoöppningen
js = js.replace('try { open(); } catch (e1) {}', 'try { open(); } catch (e1) { window.__KOCK_FEL = e1; }');
const dom = new JSDOM(html, {
  url: 'https://tokke2.github.io/recept/recept/bakning/proteinsockerkaka.html?kock=1',
  runScripts: 'outside-only',
  pretendToBeVisual: true
});
const w = dom.window;
w.addEventListener('error', e => console.log('WINDOW-ERROR:', e.message));
try {
  w.eval(js);
  console.log('recept.js laddat OK');
} catch (e) {
  console.log('LOAD-FEL:', e.message);
}
setTimeout(() => {
  const fel = w.__KOCK_FEL;
  if (fel) {
    console.log('OPEN-FEL:', fel.message);
    console.log(fel.stack ? fel.stack.split('\n').slice(0, 4).join('\n') : '');
  } else {
    console.log('open() utan kastat fel');
  }
  const ov = w.document.querySelector('.no-print[style*="z-index:1000"], div[style*="z-index:1000"]');
  console.log('overlay finns:', !!ov, '· barn:', ov ? ov.children.length : '-',
    '· innerHTML-längd:', ov ? ov.innerHTML.length : '-');
  process.exit(0);
}, 700);
