/* Kinovar-Siegel: verschlüsselt kurze Nachrichten zwischen Handy-Seite und Fernseher.
   Der Schlüssel steht nur im QR-Code (hinter dem #, geht nie an einen Server). Der Übermittler (ntfy.sh) sieht nur Zeichensalat.
   Verfahren: SHA-256-HMAC als Schlüsselstrom (Zähler-Betrieb) und als Prüfsumme; jede Nachricht mit eigener Zufallszahl.
   Absichtlich in alter Schreibweise ohne Module: läuft so auf alten Fernsehern und direkt als <script> auf der Handy-Seite. */
(function (root) {
  var K = [0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5, 0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3,
    0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174, 0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967, 0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13,
    0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85, 0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3, 0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208,
    0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2];

  function sha256(m) {
    var l = m.length, n = ((l + 9 + 63) >> 6) << 6, b = new Uint8Array(n), i, j;
    b.set(m); b[l] = 0x80;
    var bits = l * 8; b[n - 4] = bits >>> 24; b[n - 3] = (bits >>> 16) & 255; b[n - 2] = (bits >>> 8) & 255; b[n - 1] = bits & 255;
    b[n - 8] = Math.floor(l / 0x20000000) & 255;
    var h = [0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19], w = new Array(64);
    for (i = 0; i < n; i += 64) {
      for (j = 0; j < 16; j++) w[j] = (b[i + 4 * j] << 24) | (b[i + 4 * j + 1] << 16) | (b[i + 4 * j + 2] << 8) | b[i + 4 * j + 3];
      for (j = 16; j < 64; j++) {
        var x = w[j - 15], y = w[j - 2];
        var s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3), s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
        w[j] = (w[j - 16] + s0 + w[j - 7] + s1) | 0;
      }
      var a = h[0], c = h[1], d = h[2], e = h[3], f = h[4], g = h[5], k = h[6], o = h[7];
      for (j = 0; j < 64; j++) {
        var S1 = ((f >>> 6) | (f << 26)) ^ ((f >>> 11) | (f << 21)) ^ ((f >>> 25) | (f << 7)), ch = (f & g) ^ (~f & k);
        var t1 = (o + S1 + ch + K[j] + w[j]) | 0;
        var S0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10)), mj = (a & c) ^ (a & d) ^ (c & d);
        var t2 = (S0 + mj) | 0;
        o = k; k = g; g = f; f = (e + t1) | 0; e = d; d = c; c = a; a = (t1 + t2) | 0;
      }
      h[0] = (h[0] + a) | 0; h[1] = (h[1] + c) | 0; h[2] = (h[2] + d) | 0; h[3] = (h[3] + e) | 0;
      h[4] = (h[4] + f) | 0; h[5] = (h[5] + g) | 0; h[6] = (h[6] + k) | 0; h[7] = (h[7] + o) | 0;
    }
    var r = new Uint8Array(32);
    for (i = 0; i < 8; i++) { r[4 * i] = h[i] >>> 24; r[4 * i + 1] = (h[i] >>> 16) & 255; r[4 * i + 2] = (h[i] >>> 8) & 255; r[4 * i + 3] = h[i] & 255; }
    return r;
  }
  function cat() { var n = 0, i, o = 0; for (i = 0; i < arguments.length; i++) n += arguments[i].length; var r = new Uint8Array(n); for (i = 0; i < arguments.length; i++) { r.set(arguments[i], o); o += arguments[i].length; } return r; }
  function hmac(key, msg) {
    var k = key.length > 64 ? sha256(key) : key, p = new Uint8Array(64), q = new Uint8Array(64), i;
    for (i = 0; i < 64; i++) { var v = i < k.length ? k[i] : 0; p[i] = v ^ 0x36; q[i] = v ^ 0x5c; }
    return sha256(cat(q, sha256(cat(p, msg))));
  }
  function utf8(s) { if (typeof TextEncoder !== 'undefined') return new TextEncoder().encode(s); var u = unescape(encodeURIComponent(s)), r = new Uint8Array(u.length); for (var i = 0; i < u.length; i++) r[i] = u.charCodeAt(i); return r; }
  function unutf8(b) { if (typeof TextDecoder !== 'undefined') return new TextDecoder('utf-8').decode(b); var s = ''; for (var i = 0; i < b.length; i++) s += String.fromCharCode(b[i]); return decodeURIComponent(escape(s)); }
  var A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_';
  function b64(b) { var s = '', i; for (i = 0; i < b.length; i += 3) { var n = (b[i] << 16) | ((b[i + 1] || 0) << 8) | (b[i + 2] || 0); s += A[n >> 18] + A[(n >> 12) & 63] + (i + 1 < b.length ? A[(n >> 6) & 63] : '') + (i + 2 < b.length ? A[n & 63] : ''); } return s; }
  function unb64(s) {
    s = String(s).replace(/=+$/, '').replace(/\+/g, '-').replace(/\//g, '_');
    var r = new Uint8Array(Math.floor(s.length * 3 / 4)), o = 0, i;
    for (i = 0; i < s.length; i += 4) {
      var a = A.indexOf(s[i]), b = A.indexOf(s[i + 1]), c = i + 2 < s.length ? A.indexOf(s[i + 2]) : 0, d = i + 3 < s.length ? A.indexOf(s[i + 3]) : 0;
      if (a < 0 || b < 0 || c < 0 || d < 0) throw new Error('Ungültige Zeichen');
      var n = (a << 18) | (b << 12) | (c << 6) | d;
      r[o++] = n >> 16; if (i + 2 < s.length) r[o++] = (n >> 8) & 255; if (i + 3 < s.length) r[o++] = n & 255;
    }
    return r.subarray(0, o);
  }
  function rand(n) { var r = new Uint8Array(n); (root.crypto || root.msCrypto).getRandomValues(r); return r; }
  function stream(key, nonce, n) {
    var out = new Uint8Array(n), i, c;
    for (i = 0, c = 0; i < n; c++) { var blk = hmac(key, cat(utf8('e'), nonce, new Uint8Array([c >>> 24, (c >>> 16) & 255, (c >>> 8) & 255, c & 255]))); for (var j = 0; j < 32 && i < n; j++) out[i++] = blk[j]; }
    return out;
  }
  function same(a, b) { if (a.length !== b.length) return false; var d = 0; for (var i = 0; i < a.length; i++) d |= a[i] ^ b[i]; return d === 0; }

  root.KvSiegel = {
    /** Text verschließen: Ergebnis ist reiner URL-sicherer Text */
    zu: function (key, text) {
      var nonce = rand(12), p = utf8(text), s = stream(key, nonce, p.length), c = new Uint8Array(p.length);
      for (var i = 0; i < p.length; i++) c[i] = p[i] ^ s[i];
      var tag = hmac(key, cat(utf8('a'), nonce, c)).subarray(0, 16);
      return b64(cat(nonce, c, tag));
    },
    /** Öffnen; null, wenn die Nachricht nicht mit diesem Schlüssel verschlossen wurde oder verändert ist */
    auf: function (key, sealed) {
      var b; try { b = unb64(sealed); } catch (e) { return null; }
      if (b.length < 28) return null;
      var nonce = b.subarray(0, 12), c = b.subarray(12, b.length - 16), tag = b.subarray(b.length - 16);
      if (!same(hmac(key, cat(utf8('a'), nonce, c)).subarray(0, 16), tag)) return null;
      var s = stream(key, nonce, c.length), p = new Uint8Array(c.length);
      for (var i = 0; i < c.length; i++) p[i] = c[i] ^ s[i];
      try { return unutf8(p); } catch (e) { return null; }
    },
    rand: rand, b64: b64, unb64: unb64, sha256: sha256, hmac: hmac
  };
})(typeof self !== 'undefined' ? self : typeof window !== 'undefined' ? window : this);
