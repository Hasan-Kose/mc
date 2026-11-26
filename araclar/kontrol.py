#!/usr/bin/env python3
"""Hard Survival metin kontrol betiği (sürüm 2).
Kullanım:
  python3 kontrol.py dosya.yml [başka.yml ...]       DeluxeMenus menüsü (lore, ad, mesaj, ses)
  python3 kontrol.py --tum lang.yml messages.yml      dil/mesaj dosyası: tüm metin değerleri
  python3 kontrol.py --tum tr.properties              .properties ve key=value .lang dosyaları
  python3 kontrol.py --coz taslak.yml [-o cikti.yml]  {{rol}} etiketlerini paletteki kodlara çevirir
  python3 kontrol.py --palet                          paleti listeler
Seçenekler: --max-px 300 (lore sınırı), --chat (320 px).
Çıkış kodu: hata varsa 1, yalnızca uyarı varsa 0.
Not: Bu dosyada renk kodları '&' olmadan tutulur ve çalışırken '&' eklenir; skill kaydı
'&#' + rakam dizilerini bozduğu için kod içinde böyle bir dizi yazılmaz."""
import re, sys, os, codecs, unicodedata

try:
    import yaml
except ImportError:
    sys.exit('PyYAML gerekli: pip install pyyaml --break-system-packages')

# ---- Palet: tek doğruluk kaynağı (sunucu-renk-paleti) ----------------------
# rol: (HEX, vanilla karşılığı, açıklama). HEX None ise rol vanilla kodla yazılır.
PALET = {
    'vurgu':         ('33EEBB', 'b', 'başlık, menü/öğe adı, ikincil tıklama oku'),
    'metin':         (None,     'f', 'birincil metin, değer'),
    'ikincil':       (None,     '7', 'giriş cümlesi, etiket'),
    'yapi':          (None,     '8', 'yalnızca yapı sembolleri ve ayırıcı'),
    'sayi':          ('FF77FF', 'd', 'adet, fiyat, süre gibi sayılar'),
    'sol_tik':       ('FFD84D', 'e', '"sol tıklayın"'),
    'sag_tik':       ('FF5C5C', 'c', '"sağ tıklayın"'),
    'olumlu':        ('5CFF8A', 'a', '(✔) ve ana aksiyon oku'),
    'olumsuz':       ('FF5C5C', 'c', '(✘)'),
    'sure':          ('FFD84D', 'e', '(⌛)'),
    'uyari':         ('FFA94D', '6', '(⚠)'),
    'bilgi':         ('5CC8FF', 'b', '(ℹ)'),
    'kilit':         (None,     '7', '(⛓)'),
    'zirh':          ('55FFFF', 'b', '⛨ zırh, koruma'),
    'savas':         ('FF5555', 'c', '⚔ ⛏ savaş, alet'),
    'uzak':          ('CC66FF', 'd', '➶ uzak mesafe'),
    'ozel':          ('FFAA00', '6', '✶ özel eşya, blok'),
    'erzak':         ('FFD27A', 'e', '⚗ erzak, destek'),
    'guardian':      ('2BC804', 'a', 'Guardian rütbesi'),
    'champion':      ('009DDB', '3', 'Champion rütbesi'),
    'warlord':       ('CD120A', '4', 'Warlord adı (yalnızca kalın ad)'),
    'warlord_metin': ('FF4436', 'c', 'Warlord, metin içinde'),
    'titan':         ('892BC4', '5', 'Titan adı (yalnızca kalın ad)'),
    'titan_metin':   ('B266FF', 'd', 'Titan, metin içinde'),
    'king':          ('FD7E00', '6', 'King rütbesi'),
    'akce':          ('FFC94D', '6', '⛃ akçe'),
    'ruh':           ('7FDBFF', 'b', '✧ ruh'),
    'kadim':         ('E8C46A', '6', '⚜ kadim parça, Kadim Çağı'),
    'tehdit':        ('FF6B6B', 'c', 'elit yaratık sembolleri ve adları'),
    'cag_cakil':     (None,     '7', '◇ Çakıl Çağı'),
    'cag_bakir':     ('E8834A', '6', '◈ Bakır Çağı'),
    'cag_demir':     ('D8D8D8', 'f', '◆ Demir Çağı'),
    'cag_elmas':     ('5CE6E6', 'b', '⬥ Elmas Çağı'),
    'cag_netherit':  ('B08FA0', 'd', '⬢ Netherit Çağı'),
}
DURUM = {'✔': 'olumlu', '✘': 'olumsuz', '⌛': 'sure', '⚠': 'uyari', 'ℹ': 'bilgi', '⛓': 'kilit'}
BG = '100010'                 # açıklama kutusu zemini
MIN_CONTRAST = 4.5
VANILLA = {'0': '000000', '1': '0000AA', '2': '00AA00', '3': '00AAAA', '4': 'AA0000', '5': 'AA00AA',
           '6': 'FFAA00', '7': 'AAAAAA', '8': '555555', '9': '5555FF', 'a': '55FF55', 'b': '55FFFF',
           'c': 'FF5555', 'd': 'FF55FF', 'e': 'FFFF55', 'f': 'FFFFFF', 'r': 'FFFFFF'}
MM_NAMED = {'black': '0', 'dark_blue': '1', 'dark_green': '2', 'dark_aqua': '3', 'dark_red': '4',
            'dark_purple': '5', 'gold': '6', 'gray': '7', 'grey': '7', 'dark_gray': '8', 'dark_grey': '8',
            'blue': '9', 'green': 'a', 'aqua': 'b', 'red': 'c', 'light_purple': 'd', 'yellow': 'e',
            'white': 'f', 'reset': 'r'}
GRADYAN_SERBEST = True        # gradyan uç renkleri palet dışı olabilir (yalnızca ad satırında)

def kod(rol):
    """Rol adını dosyaya yazılacak renk koduna çevirir."""
    hx, van, _ = PALET[rol]
    return '&' + ('#' + hx if hx else van)

# ---- Ses sözlüğü (sunucu-ses-sozlugu): Bukkit adı ve namespaced karşılığı -----
SESLER = {
    'BLOCK_ENDER_CHEST_OPEN': 'block.ender_chest.open', 'UI_BUTTON_CLICK': 'ui.button.click',
    'ITEM_BOOK_PAGE_TURN': 'item.book.page_turn', 'ENTITY_EXPERIENCE_ORB_PICKUP': 'entity.experience_orb.pickup',
    'ENTITY_PLAYER_LEVELUP': 'entity.player.levelup', 'ENTITY_VILLAGER_NO': 'entity.villager.no',
    'BLOCK_NOTE_BLOCK_BASS': 'block.note_block.bass', 'BLOCK_BELL_USE': 'block.bell.use',
    'BLOCK_NOTE_BLOCK_PLING': 'block.note_block.pling', 'ENTITY_ENDERMAN_TELEPORT': 'entity.enderman.teleport',
    'BLOCK_AMETHYST_BLOCK_CHIME': 'block.amethyst_block.chime', 'BLOCK_IRON_DOOR_CLOSE': 'block.iron_door.close'}
SES_KABUL = set(SESLER) | set(SESLER.values()) | {'minecraft:' + v for v in SESLER.values()}

# ---- Sembol sözlüğü (sunucu-sembol-sozlugu): katman → semboller -----------------
SOZLUK = {
    'durum':     '✔✘⌛⚠ℹ⛓',
    'etkilesim': '➥',
    'yapi':      '·❖▸›─▪',
    'kategori':  '⛨⚔⛏➶✶⚗',
    'ekonomi':   '⛃✧⚜',
    'ilerleme':  '◇◈◆⬥⬢⚜',
    'tehdit':    '☠➶✺♨◎♛',
}
IZINLI = set(''.join(SOZLUK.values())) | set('•→←↑↓×÷±%#&@')
ESKI = {'🔒': '⛓', '🛡': '⛨', '🏹': '➶', '🧪': '⚗', '🔥': '♨', '✦': '✶ (kategori) veya ⬢ (Netherit Çağı)',
        '✓': '✔', '✗': '✘', '❌': '✘', '✅': '✔'}
PARA_ROL = {'⛃': 'akce', '✧': 'ruh'}

# ---- Yazı kuralları ----------------------------------------------------------
SMALLCAPS = set('ᴀʙᴄçᴅᴇғɢʜıɪᴊᴋʟᴍɴᴏöᴘʀsşᴛᴜüᴠʏᴢ')   # izin verilen tek küme
SC_YABANCI = set('ꜱꜰǫᴡ')                             # sık karışan ama izinsiz glifler
STRUCT = set('·▸›❖()▪➥─━═◆◇◈⬥|/')                  # düşük kontrastlı olabilecek yapı karakterleri
SEN_HITAP = re.compile(r'(?<![a-zçğıöşü])(tıkla|yaz|kullan|bekle|dene|seç|gir|ışınlan|al|aç|kapat)(?=[\s.!?,]|$)'
                       r'|(?<![a-zçğıöşü])(sen|senin|sana|seni|sende|yetkin yok|paran|bakiyen)(?![a-zçğıöşü])', re.I)
KOMUT = re.compile(r'/[^\s/]+(?:\s+[^\s›:]+)*')      # /kit al gibi komutlar hitap denetiminden çıkar
INGILIZCE = re.compile(r'(?<![A-Za-z])(the|you|your|please|click|player|not|has|been|with)(?![A-Za-z])', re.I)

# ---- Piksel genişliği (vanilla font) ----------------------------------------
W = {**{c: 5 for c in 'ABCDEFGHJKLMNOPQRSTUVWXYZabcdeghjmnopqrsuvwxyz0123456789#$%^&*-_+=?/~'},
     '\\': 5, 'I': 3, 'f': 4, 'k': 4, 't': 4, 'i': 1, 'l': 1, '!': 1, ':': 1, ';': 1, "'": 1, '|': 1,
     '.': 1, ',': 1, '`': 2, '"': 3, '[': 3, ']': 3, '(': 4, ')': 4, '{': 4, '}': 4, '<': 4, '>': 4,
     '@': 6, ' ': 3, 'ç': 5, 'Ç': 5, 'ş': 5, 'Ş': 5, 'ğ': 5, 'Ğ': 5, 'ö': 5, 'Ö': 5, 'ü': 5, 'Ü': 5,
     'ı': 1, 'İ': 3}
SC_PX = 6          # small caps yaklaşık genişlik (aralık hariç); minecraft-piksel-ortalama ile aynı
LORE_HEDEF, LORE_SINIR, CHAT_SINIR = 250, 300, 320

TOKEN = re.compile(
    r'&#([0-9A-Fa-f]{6})'                                  # &#RRGGBB
    r'|&x((?:&[0-9A-Fa-f]){6})'                            # &x&R&R&G&G&B&B
    r'|\{#([0-9A-Fa-f]{6})\}'                              # {#RRGGBB}
    r'|<#([0-9A-Fa-f]{6})>'                                # MiniMessage <#RRGGBB>
    r'|<(?:gradient|transition):#?([0-9A-Fa-f]{6})[^>]*>'  # gradyan: ilk renk
    r'|<(b|bold|/b|/bold)>'                                # kalınlık
    r'|<([a-z_]+)>'                                        # MiniMessage adlı renk/etiket
    r'|</[^>]+>|<[^>]+>'                                   # diğer etiketler (yer kaplamaz)
    r'|[&§]([0-9a-fk-orA-FK-OR])'                          # &a §a
    r'|(%[^%\s]+%|\{[A-Za-z0-9_.-]+\})'                    # yer tutucu
    r'|(.)', re.S)

def tokens(s):
    """(renk_hex, kalın, karakter|yer_tutucu) üretir."""
    color, bold = 'FFFFFF', False
    for m in TOKEN.finditer(s):
        g = m.groups()
        if g[0]: color, bold = g[0].upper(), False
        elif g[1]: color, bold = g[1].replace('&', '').upper(), False
        elif g[2]: color, bold = g[2].upper(), False
        elif g[3]: color = g[3].upper()
        elif g[4]: color = g[4].upper()
        elif g[5]: bold = not g[5].startswith('/')
        elif g[6]:
            if g[6] in MM_NAMED: color = VANILLA[MM_NAMED[g[6]]]
        elif g[7]:
            c = g[7].lower()
            if c == 'l': bold = True
            elif c in VANILLA: color, bold = VANILLA[c], False
        elif g[8]: yield color, bold, g[8]
        elif g[9] is not None: yield color, bold, g[9]

def width(s):
    w = 0
    for _, bold, ch in tokens(s):
        if len(ch) > 1: w += 30; continue                 # yer tutucu: yaklaşık
        base = SC_PX if ch in SMALLCAPS and ch not in W else W.get(ch, 6)
        w += base + 1 + (1 if bold and ch != ' ' else 0)
    return w

def visible(s): return ''.join(ch for _, _, ch in tokens(s))

def lum(h):
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda x: x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)

def contrast(a, b=BG):
    x, y = sorted([lum(a), lum(b)], reverse=True); return (x + 0.05) / (y + 0.05)

PALET_HEX = {hx for hx, _, _ in PALET.values() if hx} | set(VANILLA.values())
DURUM_HEX = {s: {PALET[r][0] or VANILLA[PALET[r][1]], VANILLA[PALET[r][1]]} for s, r in DURUM.items()}

def bozuk_kaliplar():
    """Skill kaydında '&#' + rakamlar silinince kalan parçalar (ör. CFF8A)."""
    out = {}
    for rol, (hx, _, _) in PALET.items():
        if not hx: continue
        m = re.match(r'\d+', hx)
        if m:
            for n in range(1, len(m.group()) + 1):
                rest = hx[n:]
                if len(rest) >= 4: out[rest] = rol
    return out
BOZUK = bozuk_kaliplar()

# ---- Kontroller --------------------------------------------------------------
TRAIL_SYM = re.compile(r'\s*\(\s*([✔✘⌛⚠ℹ⛓])\s*\)\s*$')
CUMLE_SONU = re.compile(r'[.!?…]$')

def cumle_mi(vis):
    """--tum modunda: en az 3 kelime ve küçük harf içeren metin cümle sayılır."""
    v = TRAIL_SYM.sub('', vis).strip()
    return len(v.split()) >= 3 and re.search(r'[a-zçğıöşü]', v) is not None

def check_line(line, nxt, kind, max_px, out, tum=False):
    raw = line
    # 0) Bozuk/yarım renk kodu ve çözülmemiş rol etiketi
    for m in re.finditer(r'\{\{([a-z_]+)\}\}', raw):
        out.append(('HATA', f'çözülmemiş rol etiketi {{{{{m.group(1)}}}}}: --coz ile çevir'))
    for m in re.finditer(r'&#(?![0-9A-Fa-f]{6})([0-9A-Fa-f]{0,6})', raw):
        out.append(('HATA', f'eksik HEX kodu: &#{m.group(1)}'))
    for frag, rol in BOZUK.items():
        for m in re.finditer(r'(?<![#0-9A-Fa-f])' + frag + r'(?![0-9A-Fa-f])', raw, re.I):
            out.append(('HATA', f'bozuk renk kodu "{m.group()}": {rol} rengi {kod(rol)} olmalı'))
    vis = visible(line).rstrip()
    if not vis.strip(): return
    if kind == 'sound':
        out.append(('UYARI', f'{line} ses sözlüğünde yok')); return
    if kind == 'title':                   # envanter başlığı açık zeminde; yalnızca glif denetimi
        yab = sorted({c for c in vis if c in SC_YABANCI})
        if yab: out.append(('HATA', 'izinsiz small caps glifi: ' + ' '.join(yab) + ' (s, ғ kullan)'))
        return
    if kind == 'chat': max_px = max(max_px, CHAT_SINIR)
    sentence = kind in ('lore', 'chat') and (not tum or cumle_mi(vis))
    is_header = '❖' in vis
    # 1) Durum sembolü: yer, parantez, renk
    for m in re.finditer(r'\(([✔✘⌛⚠ℹ⛓])\)', vis):
        sym = m.group(1)
        if vis[m.end():].strip():
            out.append(('HATA', f'({sym}) satırın sonunda olmalı'))
        elif kind != 'name' and sentence and not re.search(r'[.!?]\s*$', vis[:m.start()]):
            out.append(('HATA', f'({sym}) öncesinde cümle noktayla bitmeli'))
    for m in re.finditer(r'(?<!\()([✔✘⌛⚠ℹ⛓])(?!\))', vis):
        out.append(('UYARI', f'{m.group(1)} parantezsiz; (sembol) biçiminde ve satır sonunda olmalı'))
    for col, _, ch in tokens(line):
        if ch in DURUM_HEX and col not in DURUM_HEX[ch]:
            out.append(('UYARI', f'{ch} rengi #{col}; beklenen {kod(DURUM[ch])}'))
    # 1b) Sembol sözlüğü: eski, temel düzlem dışı, sözlük dışı, parantez, para yeri ve rengi
    for ch in dict.fromkeys(vis):
        if ch in ESKI:
            out.append(('HATA', f'{ch} kaldırıldı; yerine {ESKI[ch]} kullan'))
        elif ord(ch) > 0xFFFF:
            out.append(('HATA', f'{ch} temel düzlem (BMP) dışında; oyunda kutu görünebilir'))
        elif (unicodedata.category(ch) == 'So' and ch not in IZINLI and ch not in DURUM
              and not 0xE000 <= ord(ch) <= 0xF8FF):
            out.append(('UYARI', f'{ch} sembol sözlüğünde yok (kaynak paketi glifi değilse sözlüğe ekle)'))
    for m in re.finditer(r'\((\S)\)', vis):
        if m.group(1) not in DURUM and unicodedata.category(m.group(1)).startswith('S'):
            out.append(('HATA', f'({m.group(1)}) parantezli yazım yalnızca durum sembolleri içindir'))
    for m in re.finditer(r'([⛃✧])\s*\d', vis):
        out.append(('UYARI', f'{m.group(1)} sayıdan sonra yazılır: "15.000 {m.group(1)}"'))
    for col, _, ch in tokens(line):
        if ch in PARA_ROL:
            beklenen = {PALET[PARA_ROL[ch]][0], VANILLA[PALET[PARA_ROL[ch]][1]]}
            if col not in beklenen:
                out.append(('UYARI', f'{ch} rengi #{col}; beklenen {kod(PARA_ROL[ch])}'))
    # 2) Cümle sonu
    if sentence and not is_header:
        core = TRAIL_SYM.sub('', vis).rstrip()
        cont = nxt is not None and visible(line).lstrip()[:1] == visible(nxt).lstrip()[:1] == '·'
        if core and not CUMLE_SONU.search(core) and not cont and not core.endswith(':'):
            out.append(('HATA', 'cümle sonunda nokta yok'))
    # 3) Small caps
    if is_header:
        title = vis.split('❖', 1)[1].replace('❖', '').strip()
        bad = sorted({c for c in title if c not in SMALLCAPS and c != ' '})
        if bad: out.append(('HATA', 'başlıkta izin verilmeyen karakter: ' + ' '.join(bad)))
    yab = sorted({c for c in vis if c in SC_YABANCI})
    if yab: out.append(('HATA', 'izinsiz small caps glifi: ' + ' '.join(yab) + ' (s, ғ kullan)'))
    for word in re.findall(r'\S+', vis):
        letters = [c for c in word if c.isalpha()]
        sc = sum(c in SMALLCAPS - set('çısşöü') for c in letters)
        low = sum(c in 'abcdefghjklmnopqrtuvwxyzğ' for c in letters)
        if sc and low:
            out.append(('HATA', f'karışık yazı "{word}": small caps ile normal harf aynı kelimede')); break
    # 4) Hitap ve İngilizce kalıntı (yalnızca cümleler)
    if sentence:                       # tek kelimelik düğme adları (Kapat) hariç
        m = SEN_HITAP.search(KOMUT.sub('', vis))
        if m: out.append(('UYARI', f'"sen" hitabı olabilir ("{m.group().strip()}"); "siz" kullanılmalı'))
        m = INGILIZCE.search(re.sub(r'%[^%\s]+%|\{[A-Za-z0-9_.-]+\}', '', KOMUT.sub('', vis)))
        if m: out.append(('UYARI', f'İngilizce kalıntı olabilir ("{m.group()}")'))
    # 5) Piksel genişliği
    px = width(line)
    if px > max_px: out.append(('UYARI', f'{px} px, sınır {max_px} px'))
    # 6) Kontrast ve palet dışı renk
    gradyan = bool(re.search(r'<(gradient|transition):', line))
    run_col, run = None, ''
    for col, _, ch in list(tokens(line)) + [(None, False, '')]:
        if col != run_col:
            if run_col and re.search(r'[A-Za-zÇĞİÖŞÜçğıöşüᴀ-ᴢ0-9]', run):
                c = contrast(run_col)
                if c < MIN_CONTRAST:
                    out.append(('UYARI', f'düşük kontrast {c:.1f}:1 (#{run_col}) → "{run.strip()[:30]}"'))
                if run_col not in PALET_HEX and not (gradyan and GRADYAN_SERBEST):
                    out.append(('UYARI', f'palet dışı renk #{run_col} → "{run.strip()[:30]}"'))
            run_col, run = col, ''
        run += ch if ch and ch not in STRUCT else ''


# ---- Dosya okuma -------------------------------------------------------------
def walk_menu(node, path, items):
    if isinstance(node, dict):
        for k, v in node.items():
            k = str(k)
            if k == 'lore' and isinstance(v, list):
                items.append((path + '.lore', 'lore', [x for x in v if isinstance(x, str)]))
            elif k == 'menu_title' and isinstance(v, str):
                items.append((path + '.' + k, 'title', [v]))
            elif k in ('display_name', 'name') and isinstance(v, str):
                items.append((path + '.' + k, 'name', [v]))
            elif k.endswith('commands') and isinstance(v, list):
                msgs = [re.sub(r'^\[(message|broadcast)\]\s*', '', x) for x in v
                        if isinstance(x, str) and re.match(r'^\[(message|broadcast)\]', x)]
                if msgs: items.append((path + '.' + k, 'chat', msgs))
                for x in v:
                    m = re.match(r'^\[sound\]\s*(\S+)', x) if isinstance(x, str) else None
                    if m and m.group(1) not in SES_KABUL and m.group(1).upper() not in SES_KABUL:
                        items.append((path + '.' + k, 'sound', [m.group(1)]))
            else: walk_menu(v, path + '.' + k, items)
    elif isinstance(node, list):
        for i, v in enumerate(node): walk_menu(v, f'{path}[{i}]', items)

KIMLIK = re.compile(r'^(?:[A-Z0-9_]+|[a-z0-9]+(?:[_.:/-][a-z0-9_]+)+|-?\d+(?:\.\d+)?|true|false)$')
RENKLI = re.compile(r'[&§][0-9a-fk-orx#]|<[#a-z/]', re.I)

def kimlik_mi(s):
    """Renk kodu içermeyen enum/anahtar/sayı değeri (SQLITE, ui.button.click, 30): metin değil."""
    return not RENKLI.search(s) and bool(KIMLIK.match(s.strip()))

def walk_all(node, path, items):
    """--tum: tüm metin değerleri. Liste = lore benzeri blok, tek değer = sohbet mesajı."""
    if isinstance(node, dict):
        for k, v in node.items():
            k = str(k)
            if 'sound' in k.lower() and isinstance(v, str):
                name = v.split()[0] if v.split() else v
                if name not in SES_KABUL and name.upper() not in SES_KABUL:
                    items.append((path + '.' + k, 'sound', [name]))
                continue
            walk_all(v, path + '.' + k, items)
    elif isinstance(node, list):
        strs = [x for x in node if isinstance(x, str)]
        if strs and len(strs) == len(node):
            if any(visible(x).strip() and not kimlik_mi(x) for x in strs):
                kind = 'lore' if 'lore' in path.rsplit('.', 1)[-1] else 'chat'
                items.append((path, kind, strs))
        else:
            for i, v in enumerate(node): walk_all(v, f'{path}[{i}]', items)
    elif isinstance(node, str):
        v = visible(node).strip()
        if v and not kimlik_mi(node):
            kind = 'title' if path.endswith('title') and 'sub' not in path else 'chat'
            items.append((path, kind, [node]))

def read_properties(f):
    """key=value dosyaları (.properties, .lang). Kaçışlı unicode çözülür."""
    data, cur = {}, None
    for line in open(f, encoding='utf-8', errors='replace'):
        line = line.rstrip('\n')
        if cur:
            data[cur] += line.lstrip().rstrip('\\'); cur = cur if line.endswith('\\') else None; continue
        if not line.strip() or line.lstrip()[:1] in '#!': continue
        m = re.match(r'\s*([^=:\s]+)\s*[=:]\s?(.*)$', line)
        if not m: continue
        key, val = m.group(1), m.group(2)
        if val.endswith('\\'): cur, val = key, val[:-1]
        data[key] = val
    for k, v in data.items():
        if '\\' in v:
            try: data[k] = v.encode('latin-1', 'backslashreplace').decode('unicode_escape')
            except Exception: pass
    return data

def load(f):
    if f.endswith(('.properties', '.lang')): return read_properties(f)
    return yaml.safe_load(open(f, encoding='utf-8'))

# ---- {{rol}} çözme -----------------------------------------------------------
def coz(src, dst):
    text = open(src, encoding='utf-8').read()
    bilinmeyen = sorted({m for m in re.findall(r'\{\{([a-z_]+)\}\}', text) if m not in PALET})
    text = re.sub(r'\{\{([a-z_]+)\}\}', lambda m: kod(m.group(1)) if m.group(1) in PALET else m.group(0), text)
    open(dst, 'w', encoding='utf-8').write(text)
    print(f'{src} → {dst}: rol etiketleri çevrildi.')
    if bilinmeyen: print('  HATA  bilinmeyen rol: ' + ', '.join(bilinmeyen)); return 1
    return 0

def main(argv):
    if '--palet' in argv:
        for r, (hx, van, a) in PALET.items(): print(f'{{{{{r}}}}}'.ljust(18), kod(r).ljust(10), f'&{van}'.ljust(4), a)
        return 0
    if '--coz' in argv:
        src = [a for a in argv if not a.startswith('-')][0]
        dst = argv[argv.index('-o') + 1] if '-o' in argv else src
        return coz(src, dst)
    tum = '--tum' in argv
    max_px = CHAT_SINIR if '--chat' in argv else LORE_SINIR
    args = list(argv)
    if '--max-px' in args:
        i = args.index('--max-px'); max_px = int(args[i + 1]); del args[i:i + 2]
    files = [a for a in args if not a.startswith('--')]
    errs = warns = 0
    for f in files:
        print(f'\n■ {os.path.basename(f)}' + ('  (tüm metinler)' if tum else ''))
        try: data = load(f)
        except Exception as e:
            print(f'  HATA  dosya okunamadı: {str(e).splitlines()[0]}'); errs += 1; continue
        items = []
        (walk_all if tum else walk_menu)(data, '', items)
        for path, kind, lines in items:
            for i, line in enumerate(lines):
                out = []
                check_line(line, lines[i + 1] if i + 1 < len(lines) else None, kind, max_px, out, tum)
                for lvl, msg in dict.fromkeys(out):
                    loc = path.lstrip('.') + (f'[{i}]' if len(lines) > 1 else '')
                    print(f'  {lvl:5} {loc}: {msg}\n        {line[:90]}')
                    errs += lvl == 'HATA'; warns += lvl == 'UYARI'
    print(f'\nSonuç: {errs} hata, {warns} uyarı.')
    return 1 if errs else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
