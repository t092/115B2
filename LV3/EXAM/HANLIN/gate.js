(function () {
  var STORAGE_KEY = 'hanlin_exam_auth';
  var SALT = 'hanlin-a-v1:';
  var PASS_HASH = 'a1022149a3af2f73f44196d8b225b1d82678c1a8b495b06bde529ffad5d59467'; // SHA-256(SALT + 密碼)
  var html = document.documentElement;
  var unlocked = false;
  try { unlocked = sessionStorage.getItem(STORAGE_KEY) === '1'; } catch (e) {}
  if (unlocked) return;

  html.classList.add('hanlin-locked');
  var style = document.createElement('style');
  style.textContent = [
    'html.hanlin-locked body > *:not(.hanlin-gate){display:none !important}',
    'html.hanlin-locked{overflow:hidden;background:#f5f1ea}',
    '.hanlin-gate{position:fixed;inset:0;z-index:2147483647;display:flex;align-items:center;justify-content:center;padding:20px;background:linear-gradient(135deg,#2b2118,#4a3526)}',
    '.hanlin-gate__box{width:100%;max-width:380px;background:#fffdf8;border:1px solid #e2d7c7;border-radius:16px;box-shadow:0 18px 45px rgba(0,0,0,.35);padding:26px 24px;font-family:"Noto Sans TC","Microsoft JhengHei",system-ui,sans-serif;color:#2b2118}',
    '.hanlin-gate__title{margin:0 0 6px;font-size:1.3rem;line-height:1.4}',
    '.hanlin-gate__desc{margin:0 0 18px;color:#7a6a5a;font-size:.92rem;line-height:1.6}',
    '.hanlin-gate__input{width:100%;box-sizing:border-box;padding:12px 14px;border:2px solid #d8c9b6;border-radius:10px;font-size:1.05rem;letter-spacing:.08em;background:#fff;color:#2b2118;outline:none}',
    '.hanlin-gate__input:focus{border-color:#8b3a2e}',
    '.hanlin-gate__btn{width:100%;margin-top:12px;padding:12px 14px;border:0;border-radius:10px;background:#8b3a2e;color:#fff;font-size:1rem;font-weight:700;cursor:pointer}',
    '.hanlin-gate__btn:hover{filter:brightness(1.08)}',
    '.hanlin-gate__btn:disabled{opacity:.6;cursor:wait}',
    '.hanlin-gate__err{min-height:1.4em;margin:10px 0 0;color:#b3261e;font-size:.88rem}'
  ].join('');
  document.head.appendChild(style);

  /* 純 JS SHA-256（不依賴 crypto.subtle，file:// 也能用） */
  function sha256(str) {
    var H = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19];
    var K = [
      0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
      0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
      0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
      0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
      0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
      0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
      0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
      0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2
    ];
    function rotr(x, n) { return (x >>> n) | (x << (32 - n)); }
    var bytes = [];
    for (var i = 0; i < str.length; i++) bytes.push(str.charCodeAt(i) & 255);
    var bitLen = bytes.length * 8;
    bytes.push(0x80);
    while (bytes.length % 64 !== 56) bytes.push(0);
    var hi = Math.floor(bitLen / 4294967296) >>> 0;
    var lo = bitLen >>> 0;
    bytes.push((hi >>> 24) & 255, (hi >>> 16) & 255, (hi >>> 8) & 255, hi & 255);
    bytes.push((lo >>> 24) & 255, (lo >>> 16) & 255, (lo >>> 8) & 255, lo & 255);
    var h = H.slice();
    for (var off = 0; off < bytes.length; off += 64) {
      var w = new Array(64);
      for (i = 0; i < 16; i++) {
        w[i] = ((bytes[off + i * 4] << 24) | (bytes[off + i * 4 + 1] << 16) | (bytes[off + i * 4 + 2] << 8) | bytes[off + i * 4 + 3]) >>> 0;
      }
      for (i = 16; i < 64; i++) {
        var s0 = (rotr(w[i - 15], 7) ^ rotr(w[i - 15], 18) ^ (w[i - 15] >>> 3)) >>> 0;
        var s1 = (rotr(w[i - 2], 17) ^ rotr(w[i - 2], 19) ^ (w[i - 2] >>> 10)) >>> 0;
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) >>> 0;
      }
      var a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], hh = h[7];
      for (i = 0; i < 64; i++) {
        var S1 = (rotr(e, 6) ^ rotr(e, 11) ^ rotr(e, 25)) >>> 0;
        var ch = ((e & f) ^ (~e & g)) >>> 0;
        var t1 = (hh + S1 + ch + K[i] + w[i]) >>> 0;
        var S0 = (rotr(a, 2) ^ rotr(a, 13) ^ rotr(a, 22)) >>> 0;
        var maj = ((a & b) ^ (a & c) ^ (b & c)) >>> 0;
        var t2 = (S0 + maj) >>> 0;
        hh = g; g = f; f = e; e = (d + t1) >>> 0;
        d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      h[0] = (h[0] + a) >>> 0; h[1] = (h[1] + b) >>> 0; h[2] = (h[2] + c) >>> 0; h[3] = (h[3] + d) >>> 0;
      h[4] = (h[4] + e) >>> 0; h[5] = (h[5] + f) >>> 0; h[6] = (h[6] + g) >>> 0; h[7] = (h[7] + hh) >>> 0;
    }
    var out = '';
    for (i = 0; i < 8; i++) out += ('00000000' + h[i].toString(16)).slice(-8);
    return out;
  }

  function utf8(str) {
    return unescape(encodeURIComponent(str));
  }

  function unlock() {
    try { sessionStorage.setItem(STORAGE_KEY, '1'); } catch (e) {}
    html.classList.remove('hanlin-locked');
    var existing = document.querySelector('.hanlin-gate');
    if (existing) existing.remove();
  }

  function build() {
    var gate = document.createElement('div');
    gate.className = 'hanlin-gate';
    gate.setAttribute('role', 'dialog');
    gate.setAttribute('aria-modal', 'true');
    gate.setAttribute('aria-labelledby', 'hanlin-gate-title');
    gate.innerHTML =
      '<div class="hanlin-gate__box">' +
        '<h2 class="hanlin-gate__title" id="hanlin-gate-title">🔒 考卷解析 · 請輸入密碼</h2>' +
        '<p class="hanlin-gate__desc">此區為平常考 A 卷解析，僅供教師與授權人員查看。請輸入密碼後進入。</p>' +
        '<form class="hanlin-gate__form" autocomplete="off">' +
          '<label for="hanlin-gate-input" style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)">密碼</label>' +
          '<input class="hanlin-gate__input" id="hanlin-gate-input" type="password" inputmode="numeric" name="pw" placeholder="請輸入密碼" autocomplete="off" required>' +
          '<button class="hanlin-gate__btn" type="submit">進入考卷解析</button>' +
          '<p class="hanlin-gate__err" role="alert" aria-live="assertive"></p>' +
        '</form>' +
      '</div>';
    document.body.appendChild(gate);
    var form = gate.querySelector('.hanlin-gate__form');
    var input = gate.querySelector('.hanlin-gate__input');
    var btn = gate.querySelector('.hanlin-gate__btn');
    var err = gate.querySelector('.hanlin-gate__err');
    input.focus();
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var value = input.value;
      if (!value) { err.textContent = '請輸入密碼'; return; }
      btn.disabled = true;
      err.textContent = '';
      setTimeout(function () {
        if (sha256(utf8(SALT + value)) === PASS_HASH) {
          unlock();
        } else {
          btn.disabled = false;
          err.textContent = '密碼錯誤，請再試一次。';
          input.select();
        }
      }, 120);
    });
    input.addEventListener('input', function () { err.textContent = ''; });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', build);
  } else {
    build();
  }
})();
