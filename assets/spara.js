/* ============================================================
   PLATS: /assets/spara.js  (assets-mappen i repo-roten)
   ============================================================
   DIREKT-SPARA TILL GITHUB – Mitt Maskinkök
   ============================================================
   Central modul som sparar filer DIREKT i repot från webbläsaren
   (ingen nedladdning/uppladdning) via GitHub:s API.

   Kräver en personlig GitHub-nyckel (token) – skapas EN gång:
     1. github.com/settings/personal-access-tokens/new
     2. Token name: "Mitt Maskinkök" · Expiration: 1 år
     3. Repository access: Only select repositories → Tokke2/recept
     4. Permissions → Contents → Read and write
     5. Generate token → kopiera → klistra in när sidan frågar

   Nyckeln sparas ENDAST i din egen webbläsare (localStorage).

   API (används av nytt-recept.html & generator.html):
     __MK_SPARA.save(path, content, message)  → Promise<{ok, url, error}>
     __MK_SPARA.hasToken() / clearToken()
   ============================================================ */
(function () {
  'use strict';
  if (window.__MK_SPARA) return;

  var OWNER = 'Tokke2', REPO = 'recept', BRANCH = 'main';
  var TOKEN_KEY = 'mk-gh-token';
  var UNLOCK_KEY = 'mk-edit-unlocked';   // samma upplåsning som ✏️-redigering
  /* ⏲️ SPEC 249: upplåsningen gäller 30 min (förnyas vid användning) –
     förr satt den tills fliken stängdes. */
  var UNLOCK_MS = 30 * 60 * 1000;
  var DYGN_KEY = 'mk-unlock-24h';   /* 🕐 SPEC 311: ägarens 24h-kryssruta */
  function lasUpp() { try { sessionStorage.setItem(UNLOCK_KEY, String(Date.now())); } catch (e) {} }
  function lasUpp24() { try { localStorage.setItem(DYGN_KEY, String(Date.now() + 24 * 60 * 60 * 1000)); } catch (e) {} }
  function loggaUtAllt() {
    try { sessionStorage.removeItem(UNLOCK_KEY); } catch (e) {}
    try { localStorage.removeItem(DYGN_KEY); } catch (e) {}
  }
  function arUpplast() {
    try {
      var d24 = parseInt(localStorage.getItem(DYGN_KEY), 10);
      if (d24) {
        if (Date.now() < d24) return true;   /* 🕐 24h-läget gäller */
        localStorage.removeItem(DYGN_KEY);   /* utgånget → städa */
      }
    } catch (e0) {}
    try {
      var v = sessionStorage.getItem(UNLOCK_KEY);
      if (!v) return false;
      if (v === '1') { lasUpp(); return true; }   /* äldre session → uppgradera */
      var t = +v;
      if (t && Date.now() - t < UNLOCK_MS) { lasUpp(); return true; }
      sessionStorage.removeItem(UNLOCK_KEY);
    } catch (e) {}
    return false;
  }

  /* ============================================================
     🔒 LÖSENORDSGATE – samma lösenord som i json/las.json
     (byts på GitHub – ETT ställe för allt: redigering + uppladdning)
     ============================================================ */
  async function sha256(text) {
    var buf = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(text));
    return Array.prototype.map.call(new Uint8Array(buf), function (b) {
      return b.toString(16).padStart(2, '0');
    }).join('');
  }

  async function getLock() {
    var paths = [(window.__MK_ROT || '') + 'json/las.json', 'json/las.json', '../json/las.json', '../../json/las.json'];
    for (var i = 0; i < paths.length; i++) {
      try {
        var d = await (await fetch(paths[i] + '?v=' + Date.now(), { cache: 'no-store' })).json();
        return {
          pw: String(d.losenord || ''),
          hash: String(d.losenord_hash || '').toLowerCase().trim(),
          pinHash: String(d.pin_hash || '').toLowerCase().trim(),
          pinSalt: String(d.pin_salt || '').toLowerCase().trim(),
          pinIter: parseInt(d.pin_iter, 10) || 0,
          pinKdf: String(d.pin_kdf || ''),
          pinDatum: String(d.pin_datum || ''),
          pinLage: String(d.pin_lage || ''),
          engangsSalt: String(d.engangs_salt || '').toLowerCase().trim(),
          engangsIter: parseInt(d.engangs_iter, 10) || 0,
          engangsHash: String(d.engangs_hash || '').toLowerCase().trim(),
          egenPin: d.egen_pin === true,
          epost: String(d.epost || ''),
          on: d.las_redigering !== false
        };
      } catch (e) {}
    }
    return { pw: '', hash: '', pinHash: '', pinSalt: '', pinIter: 0, pinKdf: '', pinDatum: '', epost: '', on: false };  // ingen låsfil = inget lås
  }

  async function checkPassword(input, lock) {
    if (lock.hash) {
      try { return (await sha256(input)) === lock.hash; } catch (e) {}
    }
    return lock.pw ? input === lock.pw : false;
  }

  function askPassword(lock) {
    return new Promise(function (resolve) {
      var bg = document.createElement('div');
      bg.className = 'no-print';
      /* z-index 450: ALLTID över sidlåset (400) – annars syns inte fältet! */
      bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:450;display:flex;align-items:center;justify-content:center;padding:16px;';
      bg.innerHTML =
        '<div id="mkSpPw" style="background:#fff;border-radius:16px;max-width:380px;width:100%;padding:26px 28px;text-align:center;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
          '<div style="font-size:2rem;">🔒</div>' +
          '<h3 style="margin:6px 0 4px;">Uppladdning är låst</h3>' +
          '<p style="font-size:.88rem;color:#5f6e70;margin:0 0 14px;">Ange lösenordet (samma som för ✏️ redigering – ligger i json/las.json)</p>' +
          '<div style="position:relative;">' +
            '<input type="password" id="mkSpIn" placeholder="Lösenord" autocomplete="off" style="width:100%;padding:12px 44px 12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:1rem;box-sizing:border-box;">' +
            '<button type="button" id="mkSpEye" title="Visa/dölj lösenordet" aria-label="Visa lösenordet" ' +
              'style="position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:none;' +
              'font-size:1.15rem;cursor:pointer;padding:4px;line-height:1;">👁️</button>' +
          '</div>' +
          '<div id="mkSpMsg" style="color:#c0392b;font-size:.82rem;min-height:18px;margin-top:6px;"></div>' +
          '<div style="display:flex;gap:10px;margin-top:10px;">' +
            '<button id="mkSpOk" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">🔓 Lås upp</button>' +
            '<button id="mkSpNej" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer;">Avbryt</button>' +
          '</div>' +
        '</div>';
      document.body.appendChild(bg);
      var input = bg.querySelector('#mkSpIn');
      setTimeout(function () { input.focus(); }, 120);

      /* 👁️ Visa/dölj lösenordet */
      bg.querySelector('#mkSpEye').addEventListener('click', function () {
        var show = input.type === 'password';
        input.type = show ? 'text' : 'password';
        this.textContent = show ? '🙈' : '👁️';
        input.focus();
      });
      var fel = 0;
      async function attempt() {
        if (await checkPassword(input.value, lock)) {
          lasUpp();
          bg.remove(); resolve(true);
        } else {
          fel++;
          if (fel >= 3) {
            /* 🚪 3 fel = ut till startsidan (användarens regel) */
            bg.querySelector('#mkSpMsg').textContent = '❌ 3 felaktiga försök – skickas till startsidan...';
            input.disabled = true;
            bg.querySelector('#mkSpOk').disabled = true;
            setTimeout(function () {
              location.href = (window.__MK_ROOT || './') + 'index.html';
            }, 1400);
            return;
          }
          bg.querySelector('#mkSpMsg').textContent = 'Fel lösenord – försök ' + fel + ' av 3';
          input.select();
        }
      }
      bg.querySelector('#mkSpOk').onclick = attempt;
      bg.querySelector('#mkSpNej').onclick = function () { bg.remove(); resolve(false); };
      input.addEventListener('keydown', function (e) { if (e.key === 'Enter') attempt(); });
    });
  }

  /* ============================================================
     🔢 PIN-LÅSET (användarens order 2026-11-07, punkt 142):
     · PIN ersätter lösenordet helt – väljs av admin vid FÖRSTA
       upplåsningen (gamla lösenordet krävs en sista gång)
     · Efter två kalendermånader efterfrågas ett nytt PIN-val vid nästa upplåsning
     · Adminpanelen (losenord.html) byter PIN & e-post – bakom samma PIN
     ÄRLIGHET: hashen ligger i publika json/las.json → PIN-grinden
     stoppar nyfikna, det RIKTIGA skyddet är din personliga
     GitHub-nyckel som bara finns i din webbläsare.
     ============================================================ */
  var PINSALT = 'mitt-maskinkok:';
  function pinHashOf(pin) { return sha256(PINSALT + pin); }

  /* 🔐 SPEC 249 "100 % säker PIN" (2026-07-05):
     · PBKDF2-SHA256, 310 000 varv + slumpad salt per PIN – att
       offline-knäcka hashen i publika las.json går från sekunder
       (gamla enkel-SHA256) till år för en hygglig PIN.
     · Äldre las.json (bara pin_hash) verifieras som förr tills
       nästa PIN-byte skriver nya formatet.
     · Uthållig felspärr (nedan) + 30-min-session i requireUnlock.
     ÄRLIGHET: på en statisk sajt är PIN-grinden ett UI-lås – det
     RIKTIGA skrivskyddet är GitHub-nyckeln i din webbläsare. */
  var PIN_ITER = 310000;
  function hex2buf(h) {
    var u = new Uint8Array(h.length / 2);
    for (var i = 0; i < u.length; i++) u[i] = parseInt(h.substr(i * 2, 2), 16);
    return u;
  }
  function buf2hex(b) {
    return Array.prototype.map.call(new Uint8Array(b), function (x) {
      return x.toString(16).padStart(2, '0');
    }).join('');
  }
  async function pbkdf2Hex(pin, saltHex, iter) {
    var key = await crypto.subtle.importKey('raw', new TextEncoder().encode(pin), 'PBKDF2', false, ['deriveBits']);
    var bits = await crypto.subtle.deriveBits(
      { name: 'PBKDF2', hash: 'SHA-256', salt: hex2buf(saltHex), iterations: iter }, key, 256);
    return buf2hex(bits);
  }
  async function checkPin(pin, lock) {
    if (lock.pinSalt) {
      try { return (await pbkdf2Hex(pin, lock.pinSalt, lock.pinIter || PIN_ITER)) === lock.pinHash; }
      catch (e) { return false; }   /* http/urgammal webbläsare → nekas hellre än släpps in */
    }
    return (await pinHashOf(pin)) === lock.pinHash;   /* äldre las.json */
  }

  /* 🚫 UTHÅLLIG FELSPÄRR (SPEC 249): räknaren överlever omladdning –
     6 fel totalt = 5 min, 9 fel = 30 min, 12+ fel = 2 h.
     3-fel-regeln per dialog (→ startsidan) gäller precis som förr. */
  var SPARR_KEY = 'mk-pin-sparr';
  function sparrLas() {
    try { return JSON.parse(localStorage.getItem(SPARR_KEY)) || { n: 0, till: 0 }; }
    catch (e) { return { n: 0, till: 0 }; }
  }
  function sparrSpara(o) { try { localStorage.setItem(SPARR_KEY, JSON.stringify(o)); } catch (e) {} }
  function sparrMin(n) { return n >= 12 ? 120 : n >= 9 ? 30 : n >= 6 ? 5 : 0; }
  /* Två kalendermånader; månadens sista dag används om datumet saknas. */
  function pinBytesdatum(d) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(d || '')) return null;
    var dt = new Date(d + 'T00:00:00Z');
    if (isNaN(dt.getTime()) || dt.toISOString().slice(0, 10) !== d) return null;
    var ar = dt.getUTCFullYear(), man = dt.getUTCMonth() + 2, dag = dt.getUTCDate();
    var sista = new Date(Date.UTC(ar, man + 1, 0)).getUTCDate();
    return new Date(Date.UTC(ar, man, Math.min(dag, sista)));
  }
  function pinDagarKvar(d) {
    var byte = pinBytesdatum(d);
    if (!byte) return null;
    var nu = new Date();
    return Math.ceil((byte.getTime() - Date.UTC(nu.getUTCFullYear(), nu.getUTCMonth(), nu.getUTCDate())) / 86400000);
  }
  function pinOk(p) { return typeof p === 'string' && p.length >= 4 && p.length <= 20; }   /* 🔣 punkt 176: siffror, bokstäver & specialtecken */

  function askPin(lock) {
    return new Promise(function (resolve) {
      var bg = document.createElement('div');
      bg.className = 'no-print';
      bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:450;display:flex;align-items:center;justify-content:center;padding:16px;';
      bg.innerHTML =
        '<div style="background:#fff;border-radius:16px;max-width:360px;width:100%;padding:26px 28px;text-align:center;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
          '<div style="font-size:2rem;">🔢</div>' +
          '<h3 style="margin:6px 0 4px;">Ange din PIN</h3>' +
          '<p style="font-size:.85rem;color:#5f6e70;margin:0 0 12px;">Adminlåset för redigering &amp; sparning</p>' +
          '<form id="mkPinForm" action="#">' +
          '<input type="text" name="username" value="maskinkok-admin" autocomplete="username" style="position:absolute;left:-9999px;" tabindex="-1" aria-hidden="true">' +
          '<input type="password" autocomplete="current-password" name="password" id="mkPinIn" placeholder="••••" ' +
            'style="width:100%;padding:12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:1.3rem;text-align:center;letter-spacing:.4em;box-sizing:border-box;">' +
          '<div id="mkPinMsg" style="color:#c0392b;font-size:.82rem;min-height:18px;margin-top:6px;"></div>' +
          '<label style="display:flex;align-items:center;justify-content:center;gap:7px;font-size:.78rem;color:#5f6e70;margin-top:4px;cursor:pointer;">' +
            '<input type="checkbox" id="mkPin24" style="width:17px;height:17px;accent-color:#27ae60;"> Håll upplåst i 24 h på den här enheten</label>' +
          '<div style="display:flex;gap:10px;margin-top:10px;">' +
            '<button type="submit" id="mkPinOk" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">🔓 Lås upp</button>' +
            '<button type="button" id="mkPinNej" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer;">Avbryt</button>' +
          '</div>' +
          '</form>' +
        '</div>';
      document.body.appendChild(bg);
      var input = bg.querySelector('#mkPinIn');
      setTimeout(function () { input.focus(); }, 120);
      /* 🚫 spärrad sedan tidigare fel? */
      function sparrKoll() {
        var sp = sparrLas();
        if (sp.till <= Date.now()) return false;
        var min = Math.ceil((sp.till - Date.now()) / 60000);
        bg.querySelector('#mkPinMsg').textContent = '🚫 Spärrad ' + min + ' min till (för många felförsök)';
        input.disabled = true;
        bg.querySelector('#mkPinOk').disabled = true;
        setTimeout(function () {
          if (!document.body.contains(bg)) return;
          input.disabled = false;
          bg.querySelector('#mkPinOk').disabled = false;
          bg.querySelector('#mkPinMsg').textContent = '';
          sparrKoll();
        }, Math.min(sp.till - Date.now(), 60000) + 500);
        return true;
      }
      sparrKoll();
      var fel = 0;
      async function attempt() {
        if (sparrKoll()) return;
        if (await checkPin(input.value.trim(), lock)) {
          sparrSpara({ n: 0, till: 0 });   /* rätt PIN nollar spärren */
          try { var k24 = bg.querySelector('#mkPin24'); if (k24 && k24.checked) lasUpp24(); } catch (e24) {}
          bg.remove(); resolve(true);
        } else {
          fel++;
          var sp = sparrLas();
          sp.n++;
          var min = sparrMin(sp.n);
          if (min) sp.till = Date.now() + min * 60000;
          sparrSpara(sp);
          if (fel >= 3) {   /* 🚪 3 fel = startsidan (användarens regel) */
            bg.querySelector('#mkPinMsg').textContent = '❌ 3 felaktiga försök – skickas till startsidan...';
            input.disabled = true; bg.querySelector('#mkPinOk').disabled = true;
            setTimeout(function () { location.href = (window.__MK_ROOT || './') + 'index.html'; }, 1400);
            return;
          }
          bg.querySelector('#mkPinMsg').textContent = 'Fel PIN – försök ' + fel + ' av 3';
          input.select();
        }
      }
      bg.querySelector('#mkPinForm').addEventListener('submit', function (e) { e.preventDefault(); attempt(); });
      bg.querySelector('#mkPinNej').onclick = function () { bg.remove(); resolve(false); };
      /* Enter hanteras av formulärets submit (Bitwarden-vänligt) */
    });
  }

  /* 🔄 SPEC 301: engångskodsdialogen efter PIN-återställning */
  function askEngangs(lock) {
    return new Promise(function (resolve) {
      var bg = document.createElement('div');
      bg.className = 'no-print';
      bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:450;display:flex;align-items:center;justify-content:center;padding:16px;';
      bg.innerHTML =
        '<div style="background:#fff;border-radius:16px;max-width:380px;width:100%;padding:26px 28px;text-align:center;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
          '<div style="font-size:2rem;">🔄</div>' +
          '<h3 style="margin:6px 0 4px;">PIN-koden är återställd</h3>' +
          '<p style="font-size:.86rem;color:#5f6e70;margin:0 0 12px;">Ange <b>engångskoden</b> (du fick den i chatten). Direkt efteråt väljer du en egen PIN.</p>' +
          '<form id="mkEgForm" action="#">' +
            '<input type="password" autocomplete="one-time-code" id="mkEgIn" placeholder="kok-……" ' +
              'style="width:100%;padding:12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:1.15rem;text-align:center;box-sizing:border-box;">' +
            '<div id="mkEgMsg" style="color:#c0392b;font-size:.82rem;min-height:18px;margin-top:6px;"></div>' +
            '<div style="display:flex;gap:10px;margin-top:10px;">' +
              '<button type="submit" id="mkEgOk" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">🔓 Fortsätt</button>' +
              '<button type="button" id="mkEgNej" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer;">Avbryt</button>' +
            '</div>' +
          '</form>' +
        '</div>';
      document.body.appendChild(bg);
      var input = bg.querySelector('#mkEgIn');
      setTimeout(function () { input.focus(); }, 120);
      var fel = 0;
      bg.querySelector('#mkEgForm').addEventListener('submit', async function (e) {
        e.preventDefault();
        var ok = false;
        try { ok = (await pbkdf2Hex(input.value.trim(), lock.engangsSalt, lock.engangsIter || PIN_ITER)) === lock.engangsHash; } catch (e2) {}
        if (ok) { bg.remove(); resolve(true); return; }
        fel++;
        if (fel >= 3) {
          bg.querySelector('#mkEgMsg').textContent = '❌ 3 felaktiga försök – skickas till startsidan...';
          input.disabled = true;
          setTimeout(function () { location.href = (window.__MK_ROOT || './') + 'index.html'; }, 1400);
          return;
        }
        bg.querySelector('#mkEgMsg').textContent = 'Fel kod – försök ' + fel + ' av 3';
        input.select();
      });
      bg.querySelector('#mkEgNej').onclick = function () { bg.remove(); resolve(false); };
    });
  }

  function askNyPin(rubrik, intro) {
    return new Promise(function (resolve) {
      var bg = document.createElement('div');
      bg.className = 'no-print';
      bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:460;display:flex;align-items:center;justify-content:center;padding:16px;';
      bg.innerHTML =
        '<div style="background:#fff;border-radius:16px;max-width:380px;width:100%;padding:26px 28px;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
          '<h3 style="margin:0 0 6px;">' + rubrik + '</h3>' +
          '<p style="font-size:.85rem;color:#5f6e70;margin:0 0 12px;">' + intro + '</p>' +
          '<form id="mkNpForm" action="#">' +
          '<input type="text" name="username" value="maskinkok-admin" autocomplete="username" style="position:absolute;left:-9999px;" tabindex="-1" aria-hidden="true">' +
          '<input type="password" autocomplete="new-password" name="new-password" id="mkNp1" placeholder="Ny PIN (4–20 tecken, specialtecken OK)" style="width:100%;padding:12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:1.1rem;text-align:center;box-sizing:border-box;margin-bottom:8px;">' +
          '<input type="password" autocomplete="new-password" id="mkNp2" placeholder="Upprepa PIN" style="width:100%;padding:12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:1.1rem;text-align:center;box-sizing:border-box;">' +
          '<div id="mkNpMsg" style="color:#c0392b;font-size:.82rem;min-height:18px;margin-top:6px;"></div>' +
          '<div style="display:flex;gap:10px;margin-top:8px;">' +
            '<button type="submit" id="mkNpOk" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">💾 Spara PIN</button>' +
            '<button type="button" id="mkNpNej" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px 18px;font-weight:700;cursor:pointer;">Avbryt</button>' +
          '</div>' +
          '</form>' +
        '</div>';
      document.body.appendChild(bg);
      setTimeout(function () { bg.querySelector('#mkNp1').focus(); }, 120);
      bg.querySelector('#mkNpForm').addEventListener('submit', function (e) { e.preventDefault(); });
      bg.querySelector('#mkNpOk').onclick = function () {
        var a = bg.querySelector('#mkNp1').value.trim(), b = bg.querySelector('#mkNp2').value.trim();
        if (!pinOk(a)) { bg.querySelector('#mkNpMsg').textContent = 'PIN = 4–20 tecken'; return; }
        if (a !== b) { bg.querySelector('#mkNpMsg').textContent = 'PIN-koderna skiljer sig åt'; return; }
        bg.remove(); resolve(a);
      };
      bg.querySelector('#mkNpNej').onclick = function () { bg.remove(); resolve(null); };
    });
  }

  /* skriver nya las.json (legacy-lösenfälten försvinner för alltid) */
  async function sparaLas(nyPin, epost) {
    /* 🔐 SPEC 249: nya PIN skrivs ALLTID i PBKDF2-formatet */
    var saltB = new Uint8Array(16);
    crypto.getRandomValues(saltB);
    var salt = buf2hex(saltB);
    var hash = await pbkdf2Hex(nyPin, salt, PIN_ITER);
    var inneh = {
      _plats: '/json/las.json  (central laasfil - PIN-skyddet. Byts via adminpanelen losenord.html, aldrig for hand)',
      kommentar: 'PIN lagras som PBKDF2-SHA256 (' + PIN_ITER + ' varv, slumpad salt) - SPEC 249. Filen ar publikt lasbar; grinden stoppar nyfikna och haschen tal numera offline-angrepp. Riktiga skrivskyddet ar din personliga GitHub-nyckel i webblasaren. Nytt PIN-val efterfragas varannan manad vid nasta upplasning.',
      pin_kdf: 'pbkdf2-sha256',
      pin_salt: salt,
      pin_iter: PIN_ITER,
      pin_hash: hash,
      pin_datum: new Date().toISOString().slice(0, 10),
      egen_pin: true,   /* 🔐 SPEC 301: egen vald PIN – rotationsroboten rör den ALDRIG (Bitwarden-posten ska alltid stämma) */
      epost: String(epost || ''),
      las_redigering: true
    };
    /* via window-objektet → testbart; sessionStorage är redan upplåst här */
    var fn = (window.__MK_SPARA && window.__MK_SPARA.save) || save;
    var res = await fn('json/las.json', JSON.stringify(inneh, null, 1) + '\n', '🔢 PIN uppdaterad via adminflödet');
    return !!(res && res.ok);
  }

  async function requireUnlock() {
    var unlocked = false;
    try { unlocked = arUpplast(); } catch (e) {}
    if (unlocked) return true;
    var lock = await getLock();
    /* 🚨 SPEC 303-fixen: engångsläget är ETT LÅS – återställd PIN (tom pin_hash) får ALDRIG tolkas som avstängt lås */
    if (!lock.on || (!lock.pinHash && !lock.pw && !lock.hash && !lock.engangsHash)) return true;  // lås avstängt

    /* 🔄 SPEC 301: PIN ÅTERSTÄLLD → engångskod ur chatten → eget PIN-val (Bitwarden-vänligt) */
    if (lock.pinLage === 'aterstalld' && lock.engangsHash && !lock.pinHash) {
      if (!(await askEngangs(lock))) return false;
      lasUpp();
      var pinNy = await askNyPin('🆕 Välj din egen PIN',
        'Engångskoden stämde! Välj nu din egen PIN (4–20 tecken, specialtecken OK). Bitwarden känner igen fälten och frågar om att spara den – svara ja så är den alltid till hands.');
      if (pinNy) {
        var okS = await sparaLas(pinNy, lock.epost);
        if (!okS && window.__MK_TOAST) window.__MK_TOAST('⚠️ PIN-koden kunde inte sparas – GitHub-nyckeln behövs. Prova igen.');
      }
      return true;
    }

    /* 🔢 PIN-läget (normalfallet) */
    if (lock.pinHash) {
      if (!(await askPin(lock))) return false;
      lasUpp();
      /* ⏳ Två kalendermånader sedan senaste byte. */
      var kvar = pinDagarKvar(lock.pinDatum);
      /* 🔔 PÅMINNELSE-POPUPEN (roadmap 162, punkt 176+177): ≤3 dagar kvar →
         vänlig fråga INNAN tvånget slår till. Max en gång per session.
         ENDAST vid admin-INLOGGNINGEN (adminpanelen losenord.html) –
         aldrig mitt i en verifiering/redigering ute i köket
         (användarens förtydligande 2026-11-15). */
      var arAdminpanel = /losenord\.html$/i.test(location.pathname);
      if (arAdminpanel && kvar !== null && kvar > 0 && kvar <= 3) {
        var visad = false;
        try { visad = sessionStorage.getItem('mk-pin-pamind') === '1'; } catch (e) {}
        if (!visad) {
          try { sessionStorage.setItem('mk-pin-pamind', '1'); } catch (e) {}
          var svar = await new Promise(function (res2) {
            var pb = document.createElement('div');
            pb.className = 'no-print';
            pb.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.5);z-index:460;display:flex;align-items:center;justify-content:center;padding:16px;';
            pb.innerHTML = '<div style="background:#fff;border-radius:16px;max-width:360px;width:100%;padding:24px 26px;text-align:center;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
              '<div style="font-size:2rem;">⏳</div><h3 style="margin:6px 0 4px;">PIN-koden går ut om ' + kvar + ' dag(ar)</h3>' +
              '<p style="font-size:.86rem;color:#5f6e70;margin:0 0 14px;">Byt nu och slipp tvånget mitt i baket.</p>' +
              '<div style="display:flex;gap:10px;"><button id="mkPp1" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">🔢 Byt nu</button>' +
              '<button id="mkPp2" style="flex:1;background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px;font-weight:700;cursor:pointer;">Senare</button></div></div>';
            document.body.appendChild(pb);
            pb.querySelector('#mkPp1').onclick = function () { pb.remove(); res2(true); };
            pb.querySelector('#mkPp2').onclick = function () { pb.remove(); res2(false); };
          });
          if (svar) {
            var nyP = await askNyPin('🔢 Byt PIN', 'Välj en ny PIN (4–20 tecken – specialtecken går bra).');
            if (nyP && !(await sparaLas(nyP, lock.epost)) && window.__MK_TOAST)
              window.__MK_TOAST('⚠️ PIN-koden kunde inte sparas – den gamla gäller fortfarande.');
          }
        }
      }
      if (kvar === null || kvar <= 0) {   /* 🔄 SPEC 302: gäller även egen PIN – Bitwarden uppdaterar sin post via new-password-formuläret */
        var ny = await askNyPin('⏳ Dags för ny PIN',
          'Det är dags att byta din PIN efter två månader – välj en ny för att fortsätta. Sparar du PIN i Bitwarden föreslår den att uppdatera posten.');
        if (!ny) { loggaUtAllt(); return false; }
        if (!(await sparaLas(ny, lock.epost))) {
          loggaUtAllt();
          if (window.__MK_TOAST) window.__MK_TOAST('⚠️ PIN-koden kunde inte sparas – den gamla gäller fortfarande. Prova igen.');
          return false;
        }
      }
      return true;
    }

    /* 🆕 FÖRSTA GÅNGEN: gamla lösenordet en sista gång → skapa PIN */
    if (!(await askPassword(lock))) return false;   /* sätter UNLOCK_KEY vid rätt svar */
    var pin1 = await askNyPin('🆕 Skapa din PIN',
      'Första inloggningen med nya låset: välj en PIN (4–20 tecken – specialtecken går bra). Den ersätter lösenordet HELT och du blir ombedd att byta den varannan månad.');
    if (pin1) {
      var okSpar = await sparaLas(pin1, lock.epost);
      if (!okSpar && window.__MK_TOAST) window.__MK_TOAST('⚠️ PIN-koden kunde inte sparas – prova i adminpanelen (losenord.html).');
    }   /* avbryt → frågan kommer igen nästa pass */
    return true;
  }

  function getToken() {
    try { return localStorage.getItem(TOKEN_KEY) || ''; } catch (e) { return ''; }
  }
  function setToken(t) {
    try { localStorage.setItem(TOKEN_KEY, t.trim()); } catch (e) {}
  }
  function clearToken() {
    try { localStorage.removeItem(TOKEN_KEY); } catch (e) {}
  }

  /* UTF-8-säker base64 (åäö, emojis m.m.) */
  function b64(str) {
    return btoa(unescape(encodeURIComponent(str)));
  }

  /* ---------- Nyckel-dialog med klick-för-klick-guide ---------- */
  function askToken() {
    return new Promise(function (resolve) {
      var bg = document.createElement('div');
      bg.className = 'no-print';
      bg.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.55);z-index:300;display:flex;align-items:center;justify-content:center;padding:16px;';
      bg.innerHTML =
        '<div style="background:#fff;border-radius:16px;max-width:560px;width:100%;max-height:90vh;overflow:auto;padding:26px 28px;font-family:Segoe UI,system-ui,sans-serif;color:#2c3e50;">' +
          '<h3 style="margin:0 0 6px;">🔑 Engångsinställning: GitHub-nyckel</h3>' +
          '<p style="font-size:.9rem;color:#5f6e70;margin:0 0 14px;">För att spara direkt på sajten behövs en personlig nyckel. Tar 2 minuter – görs EN gång, sparas bara i din webbläsare.</p>' +
          '<ol style="font-size:.9rem;line-height:1.7;padding-left:20px;margin:0 0 14px;">' +
            '<li>Öppna <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener" style="color:#c0392b;font-weight:700;">github.com/settings/personal-access-tokens/new</a></li>' +
            '<li><b>Token name:</b> Mitt Maskinkök · <b>Expiration:</b> Custom → 1 år</li>' +
            '<li><b>Repository access:</b> Only select repositories → välj <b>Tokke2/recept</b></li>' +
            '<li><b>Permissions</b> → Repository permissions → <b>Contents</b> → <b>Read and write</b></li>' +
            '<li>Klicka gröna <b>Generate token</b> → kopiera koden (börjar med github_pat_...)</li>' +
          '</ol>' +
          '<div style="position:relative;">' +
            '<input type="password" id="mkGhTok" placeholder="Klistra in nyckeln här (github_pat_...)" style="width:100%;padding:12px 44px 12px 14px;border:2px solid #e8e2d8;border-radius:10px;font-size:.95rem;box-sizing:border-box;">' +
            '<button type="button" id="mkGhEye" title="Visa/dölj nyckeln" aria-label="Visa nyckeln" ' +
              'style="position:absolute;right:8px;top:50%;transform:translateY(-50%);background:none;border:none;' +
              'font-size:1.15rem;cursor:pointer;padding:4px;line-height:1;">👁️</button>' +
          '</div>' +
          '<div style="display:flex;gap:10px;margin-top:14px;">' +
            '<button id="mkGhOk" style="flex:1;background:#27ae60;color:#fff;border:none;border-radius:10px;padding:12px;font-weight:700;font-size:.95rem;cursor:pointer;">💾 Spara nyckeln</button>' +
            '<button id="mkGhAvbryt" style="background:#ecf0f1;color:#2c3e50;border:none;border-radius:10px;padding:12px 18px;font-weight:700;font-size:.95rem;cursor:pointer;">Avbryt</button>' +
          '</div>' +
          '<p style="font-size:.78rem;color:#5f6e70;margin:12px 0 0;">🔒 Nyckeln lagras endast i DIN webbläsare (localStorage) och skickas bara till api.github.com. Den kan bara ändra just detta repo.</p>' +
        '</div>';
      document.body.appendChild(bg);
      /* 👁️ Visa/dölj nyckeln */
      bg.querySelector('#mkGhEye').addEventListener('click', function () {
        var inp = bg.querySelector('#mkGhTok');
        var show = inp.type === 'password';
        inp.type = show ? 'text' : 'password';
        this.textContent = show ? '🙈' : '👁️';
        inp.focus();
      });
      bg.querySelector('#mkGhOk').onclick = function () {
        var t = bg.querySelector('#mkGhTok').value.trim();
        if (!t) { bg.querySelector('#mkGhTok').style.borderColor = '#c0392b'; return; }
        setToken(t);
        bg.remove();
        resolve(t);
      };
      bg.querySelector('#mkGhAvbryt').onclick = function () { bg.remove(); resolve(''); };
    });
  }

  async function api(path, opts) {
    var token = getToken();
    opts = opts || {};
    opts.headers = Object.assign({
      'Authorization': 'Bearer ' + token,
      'Accept': 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    }, opts.headers || {});
    return fetch('https://api.github.com/repos/' + OWNER + '/' + REPO + '/' + path, opts);
  }

  /* ---------- Spara (skapa eller uppdatera) en fil ---------- */
  /* redanB64 = true → content är REDAN base64 (binärt: bilder m.m.) */
  async function save(path, content, message, redanB64) {
    /* 🔒 Lösenord först (samma som las.json), sedan GitHub-nyckel */
    if (!(await requireUnlock())) return { ok: false, error: 'Avbrutet – lösenord krävs.' };
    if (!getToken()) {
      var t = await askToken();
      if (!t) return { ok: false, error: 'Ingen nyckel angiven' };
    }
    /* Upp till 3 försök – vid 409 (sha-konflikt: roboten hann ändra
       filen emellan) hämtas färsk sha och sparningen görs om. */
    for (var forsok = 1; forsok <= 3; forsok++) {
      try {
        var sha = null;
        var head = await api('contents/' + encodeURIComponent(path).replace(/%2F/g, '/') + '?ref=' + BRANCH + '&_=' + Date.now());
        if (head.status === 401 || head.status === 403) {
          clearToken();
          return { ok: false, error: 'Nyckeln är ogiltig eller saknar behörighet – ange en ny (sidan frågar igen).' };
        }
        if (head.ok) sha = (await head.json()).sha;

        var body = { message: message || ('Sparad via sajten: ' + path), content: redanB64 ? content : b64(content), branch: BRANCH };
        if (sha) body.sha = sha;

        var res = await api('contents/' + encodeURIComponent(path).replace(/%2F/g, '/'), {
          method: 'PUT', body: JSON.stringify(body)
        });
        if (res.ok) {
          var data = await res.json();
          return { ok: true, url: (data.content && data.content.html_url) || '' };
        }
        var err = await res.json().catch(function () { return {}; });
        if (res.status === 401 || res.status === 403) { clearToken(); return { ok: false, error: 'GitHub svarade ' + res.status + ': ' + (err.message || 'okänt fel') }; }
        if (res.status === 409 && forsok < 3) {
          /* sha-konflikt → vänta lite och försök igen med färsk sha */
          await new Promise(function (r) { setTimeout(r, 800 * forsok); });
          continue;
        }
        return { ok: false, error: 'GitHub svarade ' + res.status + ': ' + (err.message || 'okänt fel') };
      } catch (e) {
        if (forsok < 3) { await new Promise(function (r) { setTimeout(r, 800); }); continue; }
        return { ok: false, error: 'Nätverksfel: ' + e.message };
      }
    }
    return { ok: false, error: 'Gick inte efter 3 försök – prova igen om en stund.' };
  }

  /* ---------- Ta bort en fil (lösenord + nyckel krävs) ---------- */
  async function remove(path, message) {
    if (!(await requireUnlock())) return { ok: false, error: 'Avbrutet – lösenord krävs.' };
    if (!getToken()) {
      var t = await askToken();
      if (!t) return { ok: false, error: 'Ingen nyckel angiven' };
    }
    try {
      var head = await api('contents/' + encodeURIComponent(path).replace(/%2F/g, '/') + '?ref=' + BRANCH);
      if (head.status === 401 || head.status === 403) {
        clearToken();
        return { ok: false, error: 'Nyckeln är ogiltig eller saknar behörighet.' };
      }
      if (!head.ok) return { ok: false, error: 'Filen hittades inte på GitHub (' + head.status + ')' };
      var sha = (await head.json()).sha;
      var res = await api('contents/' + encodeURIComponent(path).replace(/%2F/g, '/'), {
        method: 'DELETE',
        body: JSON.stringify({ message: message || ('Borttagen via sajten: ' + path), sha: sha, branch: BRANCH })
      });
      if (!res.ok) {
        var err = await res.json().catch(function () { return {}; });
        if (res.status === 401 || res.status === 403) clearToken();
        return { ok: false, error: 'GitHub svarade ' + res.status + ': ' + (err.message || 'okänt fel') };
      }
      return { ok: true };
    } catch (e) {
      return { ok: false, error: 'Nätverksfel: ' + e.message };
    }
  }

  /* ---------- Läs en fil (för t.ex. energi.json-uppdatering) ---------- */
  async function load(path) {
    try {
      var res = await api('contents/' + encodeURIComponent(path).replace(/%2F/g, '/') + '?ref=' + BRANCH);
      if (!res.ok) return null;
      var d = await res.json();
      return decodeURIComponent(escape(atob(d.content.replace(/\n/g, ''))));
    } catch (e) { return null; }
  }

  window.__MK_SPARA = {
    save: save,
    load: load,
    remove: remove,
    unlock: requireUnlock,   /* 🔒 sidlås: nytt-recept/maskin-import låser hela sidan */
    requireUnlock: requireUnlock,   /* 🔐 SPEC 249: ett enda PIN-lås för hela sajten (redigera.js delegerar hit) */
    loggaUt: loggaUtAllt,   /* 🚪 SPEC 310: adminpanelens utloggning (30-min + 24h-läget) */
    pinByt: sparaLas,        /* 🔢 adminpanelen: (nyPin, epost) – kräver unlock först */
    pinDagarKvar: pinDagarKvar,
    lasInfo: getLock,        /* 🔢 adminpanelen: pin_datum/epost (read-only) */
    hasToken: function () { return !!getToken(); },
    clearToken: clearToken
  };

  /* ============================================================
     🔒 SIDLÅS: adminens alla /bw-admin/-sidor och maskin-import.html
     kräver PIN DIREKT vid öppning –
     inte först vid sparning. Innehållet döljs bakom en låsskärm
     tills rätt lösenord angetts (samma sessionsupplåsning som ✏️).
     ============================================================ */
  (function sidlas() {
    if (!/maskin-import\.html$|\/bw-admin(?:\/.*)?$/i.test(location.pathname)) return;
    var unlocked = false;
    try { unlocked = arUpplast(); } catch (e) {}
    if (unlocked) return;

    function visaLasskarm() {
      var skydd = document.createElement('div');
      skydd.id = 'mk-sidlas';
      skydd.className = 'no-print';
      skydd.style.cssText = 'position:fixed;inset:0;z-index:400;background:#f6f3ee;display:flex;' +
        'align-items:center;justify-content:center;padding:16px;font-family:Segoe UI,system-ui,sans-serif;';
      skydd.innerHTML =
        '<div style="text-align:center;max-width:380px;">' +
          '<div style="font-size:3rem;">🔒</div>' +
          '<h2 style="color:#2c3e50;margin:10px 0 6px;">Ägarsida</h2>' +
          '<p style="color:#5f6e70;font-size:.9rem;margin:0 0 18px;">Adminverktyget kräver din PIN-kod.</p>' +
          '<button id="mk-sidlas-open" style="background:#c0392b;color:#fff;border:none;border-radius:12px;' +
            'padding:13px 30px;font-weight:700;font-size:1rem;cursor:pointer;font-family:inherit;">🔓 Lås upp</button>' +
          '<div style="margin-top:14px;"><a href="' + (window.__MK_ROOT || './') + 'index.html" ' +
            'style="color:#a5967e;font-size:.85rem;">← Till startsidan</a></div>' +
        '</div>';
      document.body.appendChild(skydd);
      skydd.querySelector('#mk-sidlas-open').onclick = async function () {
        if (await requireUnlock()) skydd.remove();
      };
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', visaLasskarm);
    else visaLasskarm();
  })();
})();
