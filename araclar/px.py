#!/usr/bin/env python3
"""Minecraft piksel aracı (sürüm 2) · Hard Survival.
Kullanım:
  python3 px.py width  < satirlar.txt              her satırın piksel genişliği
  python3 px.py chat   < satirlar.txt              sohbet için 154 px merkeze göre ortala
  python3 px.py lore   < satirlar.txt              bloktaki en uzun satıra göre ortala
  python3 px.py dengele "metin" [--onek "&r&8· &7"] [--satir 2] [--hedef 250]
                                                   metni eşit genişlikte satırlara böl
  python3 px.py cizgi 230 [--renk "&8"]            verilen genişlikte üstü çizili ayırıcı
  python3 px.py blok menu.yml [--hedef 250]        her lore bloğunun simetri raporu
Çıkış kodu: blok modunda HATA varsa 1."""
import re, sys
from itertools import combinations

# ---- Genişlik tablosu (sunucu-metin-kontrolu ile aynı) -----------------------
W = {**{c: 5 for c in 'ABCDEFGHJKLMNOPQRSTUVWXYZabcdeghjmnopqrsuvwxyz0123456789#$%^&*-_+=?/~'},
     '\\': 5, 'I': 3, 'f': 4, 'k': 4, 't': 4, 'i': 1, 'l': 1, '!': 1, ':': 1, ';': 1, "'": 1, '|': 1,
     '.': 1, ',': 1, '`': 2, '"': 3, '[': 3, ']': 3, '(': 4, ')': 4, '{': 4, '}': 4, '<': 4, '>': 4,
     '@': 6, ' ': 3, 'ç': 5, 'Ç': 5, 'ş': 5, 'Ş': 5, 'ğ': 5, 'Ğ': 5, 'ö': 5, 'Ö': 5, 'ü': 5, 'Ü': 5,
     'ı': 1, 'İ': 3}
SMALLCAPS = set('ᴀʙᴄçᴅᴇғɢʜıɪᴊᴋʟᴍɴᴏöᴘʀsşᴛᴜüᴠʏᴢ')
SC_PX = 6            # small caps yaklaşık genişlik (aralık hariç)
BILINMEYEN = 6       # tabloda olmayan glif (· ▸ › ❖ ➥ ✔ emoji, kaynak paketi)
YER_TUTUCU = 30      # %...% ve {...} yaklaşık genişlik
LORE_HEDEF, LORE_SINIR, CHAT_MERKEZ = 250, 300, 154

TOKEN = re.compile(
    r'\{\{[a-z_]+\}\}|&#([0-9A-Fa-f]{6})|&x((?:&[0-9A-Fa-f]){6})|\{#[0-9A-Fa-f]{6}\}|<[^>]+>'
    r'|[&§]([0-9a-fk-orA-FK-OR])|(%[^%\s]+%|\{[A-Za-z0-9_.-]+\})|(.)', re.S)

def width(s):
    """Görünen piksel genişliği; her karaktere +1 aralık, kalın karaktere +1 daha."""
    w, bold = 0, False
    for m in TOKEN.finditer(s):
        if m.group(1) or m.group(2): bold = False; continue
        if m.group(3):
            c = m.group(3).lower()
            if c == 'l': bold = True
            elif c in '0123456789abcdefr': bold = False
            continue
        if m.group(4): w += YER_TUTUCU; continue
        ch = m.group(5)
        if ch is None: continue
        base = W.get(ch, SC_PX if ch in SMALLCAPS else BILINMEYEN)
        w += base + 1 + (1 if bold and ch != ' ' else 0)
    return w

def visible(s):
    return re.sub(r'\{\{[a-z_]+\}\}|&#[0-9A-Fa-f]{6}|&x(?:&[0-9A-Fa-f]){6}|[&§][0-9a-fk-orA-FK-OR]|<[^>]+>', '', s)

def pad(px):
    """Boşluk 4 px (3 + 1 aralık). Kalan 0-3 px kapatılamaz."""
    px = max(px, 0); return ' ' * (px // 4), px % 4

def center(s, merkez):
    sp, r = pad(merkez - width(s) // 2); return sp + s, r

# ---- Dengeli bölme -----------------------------------------------------------
def son_renk(s):
    """Metindeki son renk kodu (bir sonraki satırın başına taşınır)."""
    m = list(re.finditer(r'\{\{[a-z_]+\}\}|&#[0-9A-Fa-f]{6}|&x(?:&[0-9A-Fa-f]){6}|&[0-9a-fA-Fr]', s))
    return m[-1].group() if m else ''

def bol(words, k, onek):
    """Kelimeleri k satıra, en geniş ile en dar satır farkı en küçük olacak şekilde böler.
    Eşitlikte en geniş satırı küçük olan seçilir. Son satırın tek kelime kalması (yetim) engellenir."""
    n = len(words); best = None
    for cuts in combinations(range(1, n), k - 1):
        idx = (0,) + cuts + (n,)
        lines, renk = [], ''
        for a, b in zip(idx, idx[1:]):
            body = ' '.join(words[a:b])
            lines.append(onek + renk + body)
            renk = son_renk(renk + body) or renk
        if k > 1 and idx[-1] - idx[-2] == 1 and n > k: continue      # yetim kelime
        ws = [width(l) for l in lines]
        key = (max(ws) - min(ws), max(ws))
        if best is None or key < best[0]: best = (key, lines, ws)
    return best

def dengele(metin, onek='&r&8· &7', satir=None, hedef=LORE_HEDEF):
    words = metin.split()
    ks = [satir] if satir else range(1, min(len(words), 8) + 1)
    sonuc = None
    for k in ks:
        if k > len(words): break
        b = bol(words, k, onek)
        if b is None: continue
        sonuc = b
        if satir or max(b[2]) <= hedef: break
    return sonuc

# ---- Blok simetri raporu -----------------------------------------------------
def tur(line):
    v = visible(line).strip()
    if '&m' in line and not v: return 'cizgi'
    if not v: return 'bos'
    if v.startswith('❖'): return 'baslik'
    if v.startswith('·'): return 'giris'
    if v.startswith('▸'): return 'madde'
    if v.startswith('➥'): return 'tik'
    return 'diger'

def gruplar(lore):
    """Ardışık aynı türdeki satırlar bir grup olur (boş satır ve başlık ayırır)."""
    out, cur = [], []
    for i, l in enumerate(lore):
        t = tur(l)
        if cur and (t != cur[-1][1] or t in ('bos', 'baslik')):
            out.append(cur); cur = []
        cur.append((i, t, l))
    if cur: out.append(cur)
    return [g for g in out if g[0][1] not in ('bos',)]

TOLERANS = {'giris': 12, 'madde': 20, 'tik': 20}
BANT = 48            # bir satır bloğun en geniş satırından en fazla bu kadar kısa olabilir
KARDES = 20          # aynı menüdeki ana öğelerin blok genişlikleri arasındaki en büyük fark

def blok_rapor(ad, name, lore, hedef):
    msgs = []
    ws = [width(l) for l in lore]
    Wb = max(ws) if ws else 0
    nw = width(name) if name else 0
    msgs.append(('BİLGİ', f'blok genişliği {Wb} px (hedef ≤ {hedef}), ad {nw} px'))
    if Wb > LORE_SINIR: msgs.append(('HATA', f'en geniş satır {Wb} px > {LORE_SINIR} px'))
    elif Wb > hedef: msgs.append(('UYARI', f'en geniş satır {Wb} px > hedef {hedef} px'))
    if nw > Wb and lore: msgs.append(('UYARI', f'ad ({nw} px) bloktan geniş; açıklama kutusu adı esas alır, lore dar kalır'))
    for i, l in enumerate(lore):
        if tur(l) in ('giris', 'madde', 'tik') and Wb >= 180 and width(l) < Wb - BANT:
            msgs.append(('UYARI', f'[{i}] {width(l)} px, blok bandının ({Wb - BANT}-{Wb} px) altında; satırı zenginleştir'))
    for g in gruplar(lore):
        t = g[0][1]
        gw = [width(l) for _, _, l in g]
        if t in TOLERANS and len(g) > 1:
            fark = max(gw) - min(gw)
            if fark > TOLERANS[t]:
                kisa = g[gw.index(min(gw))][0]; uzun = g[gw.index(max(gw))][0]
                msgs.append(('UYARI', f'{t} grubu dengesiz: fark {fark} px (tolerans {TOLERANS[t]}); '
                                      f'en kısa satır [{kisa}] {min(gw)} px, en uzun [{uzun}] {max(gw)} px'))
        if t == 'giris' and Wb and max(gw) < 0.7 * Wb:
            msgs.append(('UYARI', f'giriş paragrafı bloğa göre dar ({max(gw)}/{Wb} px); cümleyi zenginleştir veya satır sayısını azalt'))
        if t == 'giris' and len(g) > 1 and gw[-1] < 0.6 * max(gw):
            msgs.append(('UYARI', f'giriş paragrafının son satırı çok kısa ({gw[-1]} px): yetim kelime; dengele ile yeniden böl'))
        if t == 'cizgi':
            for (i, _, l), w in zip(g, gw):
                if abs(w - Wb) > 4 and Wb:
                    msgs.append(('UYARI', f'ayırıcı [{i}] {w} px, blok {Wb} px; "px.py cizgi {Wb}" kullan'))
    return msgs, ws

def blok(dosya, hedef):
    import yaml
    data = yaml.safe_load(open(dosya, encoding='utf-8'))
    items = []
    def walk(n, p):
        if isinstance(n, dict):
            if isinstance(n.get('lore'), list): items.append((p.lstrip('.'), n.get('display_name') or n.get('name') or '', n['lore']))
            for k, v in n.items():
                if k != 'lore': walk(v, f'{p}.{k}')
        elif isinstance(n, list):
            for i, v in enumerate(n): walk(v, f'{p}[{i}]')
    walk(data, '')
    hata = 0; anabloklar = []
    for ad, name, lore in items:
        lore = [x for x in lore if isinstance(x, str)]
        msgs, ws = blok_rapor(ad, name, lore, hedef)
        if sum(1 for l in lore if visible(l).strip()) >= 6: anabloklar.append((ad, max(ws)))
        print(f'\n■ {ad}')
        for lvl, m in msgs:
            print(f'  {lvl:5} {m}'); hata += lvl == 'HATA'
        for i, (l, w) in enumerate(zip(lore, ws)):
            if visible(l).strip(): print(f'      [{i:2}] {w:3} px  {visible(l).strip()[:60]}')
    if len(anabloklar) > 1:
        lo, hi = min(anabloklar, key=lambda x: x[1]), max(anabloklar, key=lambda x: x[1])
        lvl = 'UYARI' if hi[1] - lo[1] > KARDES else 'BİLGİ'
        print(f'\n  {lvl:5} ana öğelerin blok genişliği {lo[1]}-{hi[1]} px (fark {hi[1] - lo[1]}, tolerans {KARDES}); '
              f'en dar {lo[0]}, en geniş {hi[0]}')
    print(f'\nSonuç: {hata} hata.')
    return 1 if hata else 0

# ---- Giriş noktası -------------------------------------------------------------
def opt(argv, ad, varsayilan=None, tip=str):
    if ad in argv:
        i = argv.index(ad); v = tip(argv[i + 1]); del argv[i:i + 2]; return v
    return varsayilan

def main(argv):
    if not argv: sys.exit(__doc__)
    mode, args = argv[0], argv[1:]
    if mode in ('width', 'chat', 'lore'):
        lines = [l.rstrip('\n') for l in sys.stdin]
        if mode == 'width':
            for l in lines: print(width(l), 'px |', l)
        elif mode == 'chat':
            for l in lines: c, r = center(l, CHAT_MERKEZ); print(repr(c), f'(±{r}px)')
        else:
            mx = max(width(l) for l in lines)
            for l in lines: c, r = center(l, mx // 2); print(repr(c), f'(±{r}px)')
        return 0
    if mode == 'dengele':
        onek = opt(args, '--onek', '&r&8· &7'); k = opt(args, '--satir', None, int)
        hedef = opt(args, '--hedef', LORE_HEDEF, int)
        b = dengele(' '.join(args), onek, k, hedef)
        if not b: sys.exit('Bölünemedi: kelime sayısı satır sayısından az.')
        (fark, mx), lines, ws = b
        for l, w in zip(lines, ws): print(f"  - '{l}'   # {w} px")
        print(f'  fark {fark} px, en geniş {mx} px')
        return 0
    if mode == 'cizgi':
        renk = opt(args, '--renk', '&8'); hedef = int(args[0])
        sp, r = pad(hedef)
        print(f"'{renk}&m{sp}'   # {len(sp) * 4} px (istenen {hedef}, ±{r})")
        return 0
    if mode == 'blok':
        hedef = opt(args, '--hedef', LORE_HEDEF, int)
        return blok(args[0], hedef)
    sys.exit(__doc__)

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
