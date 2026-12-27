const fs = require('fs');
const { JSDOM } = require('jsdom');
const html = fs.readFileSync('../recept/bakning/proteinsockerkaka.html', 'utf8');
const dom = new JSDOM(html, {
  url: 'https://tokke2.github.io/recept/recept/bakning/proteinsockerkaka.html?kock=1',
  runScripts: 'outside-only', pretendToBeVisual: true
});
const w = dom.window;
w.eval(fs.readFileSync('../assets/recept.js', 'utf8'));
setTimeout(() => {
  console.log('body-barn:', [...w.document.body.children].map(el =>
    el.tagName + (el.className ? '.' + el.className : '') + ' innerHTML=' + el.innerHTML.length).join(' | '));
  process.exit(0);
}, 700);
