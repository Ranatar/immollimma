// Шаги и скрип — прямо из кода фильма: node steps.js dark-gold.html steps.wav steps.json
const fs = require('fs'), [,, page, wav, log] = process.argv, src = fs.readFileSync(page, 'utf8');
const cut = (a, b) => { const i = src.indexOf(a), j = src.indexOf(b, i); if (i < 0 || j < 0) throw new Error('нет куска: ' + a); return src.slice(i, j); };
const code = [cut('const clamp = ', 'const inOut'), cut('const hash = n', 'let seed'), 'const TOTAL = 86;', cut('const way = (() => {', '/* ───────── карта следов'), cut('function synth(sr)', 'const sound = {')].join('\n');
const { steps, synth } = new Function(code + '\nreturn { steps, synth };')();
const SR = 48000, ch = synth(SR), n = ch[0].length;
// последние скрипы остаются без музыки — подняты, чтобы их было слышно
for (const a of ch) for (let i = 70 * SR | 0; i < n; i++) a[i] *= 1 + 3.5 * Math.min(1, (i / SR - 70) / 0.8);
const buf = Buffer.alloc(44 + n * 4);
buf.write('RIFF', 0); buf.writeUInt32LE(36 + n * 4, 4); buf.write('WAVEfmt ', 8); buf.writeUInt32LE(16, 16); buf.writeUInt16LE(1, 20); buf.writeUInt16LE(2, 22); buf.writeUInt32LE(SR, 24); buf.writeUInt32LE(SR * 4, 28); buf.writeUInt16LE(4, 32); buf.writeUInt16LE(16, 34); buf.write('data', 36); buf.writeUInt32LE(n * 4, 40);
for (let i = 0; i < n; i++) for (let c = 0; c < 2; c++) buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, ch[c][i])) * 32767), 44 + i * 4 + c * 2);
fs.writeFileSync(wav, buf); fs.writeFileSync(log, JSON.stringify(steps.map(s => ({ n: s.n, t: +s.t.toFixed(4), lame: s.lame, gone: s.gone, beast: +s.beast.toFixed(3), pan: +Math.max(-.7, Math.min(.7, s.x / 11)).toFixed(3) }))));
