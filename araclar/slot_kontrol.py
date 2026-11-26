#!/usr/bin/env python3
"""DeluxeMenus düzen denetimi: python3 slot_kontrol.py menu.yml [...]
Yuva çakışması, boyut dışı yuva, boş yuva, sabit buton yerleri ve sesleri denetler."""
import sys, yaml
STD = {27: dict(geri=18, kapat=22, bilgi=4), 45: dict(geri=36, kapat=40, bilgi=4, onceki=39, sonraki=41),
       54: dict(geri=45, kapat=49, bilgi=4, onceki=48, sonraki=50)}
ROLE = {'geri': ('UI_BUTTON_CLICK', ['geri', 'back']), 'kapat': (None, ['kapat', 'close']),
        'onceki': ('ITEM_BOOK_PAGE_TURN', ['onceki', 'önceki', 'prev']),
        'sonraki': ('ITEM_BOOK_PAGE_TURN', ['sonraki', 'next'])}

def slots(it):
    out = []
    raw = ([it['slot']] if 'slot' in it else []) + list(it.get('slots', []))
    for s in raw:
        s = str(s)
        if '-' in s: a, b = map(int, s.split('-')); out += range(a, b + 1)
        else: out.append(int(s))
    return out

def cmds(it): return [c for k, v in it.items() if k.endswith('commands') and isinstance(v, list) for c in v]

def main(files):
    errs = warns = 0
    for f in files:
        d = yaml.safe_load(open(f, encoding='utf-8')); size = int(d.get('size', 54)); items = d.get('items', {}) or {}
        print(f'\n■ {f} ({size} yuva)'); used = {}
        def say(l, m):
            nonlocal errs, warns; print(f'  {l:5} {m}'); errs += l == 'HATA'; warns += l == 'UYARI'
        if size % 9 or not 9 <= size <= 54: say('HATA', f'size {size}: 9-54 arası ve 9un katı olmalı')
        for name, it in items.items():
            cond = 'view_requirement' in it
            for s in slots(it):
                if not 0 <= s < size: say('HATA', f'{name}: yuva {s} menü dışında')
                used.setdefault(s, []).append((name, cond, it.get('priority')))
        for s, lst in sorted(used.items()):
            if len(lst) > 1:
                names = [n for n, _, _ in lst]; pr = [p for _, _, p in lst]
                bare = [n for n, c, p in lst if not c]
                if None not in pr and len(set(pr)) == len(pr): pass   # priority ile çözülmüş
                elif len(bare) > 1: say('HATA', f'yuva {s}: koşulsuz çakışma {bare} (priority ver ya da yuvayı ayır)')
                elif None in pr: say('UYARI', f'yuva {s}: çok durumlu öğelerde priority eksik {names}')
                else: say('HATA', f'yuva {s}: aynı priority {names}')
        empty = [s for s in range(size) if s not in used]
        if empty: say('UYARI', f'boş yuvalar (dolgu yok): {empty}')
        std = STD.get(size, {})
        for role, (snd, keys) in ROLE.items():
            for name, it in items.items():
                if any(k in name.lower() for k in keys):
                    sl = slots(it)
                    if role in std and sl and std[role] not in sl: say('UYARI', f'{name}: {role} butonu standart yuva {std[role]} yerine {sl}')
                    c = ' '.join(cmds(it))
                    if snd and snd not in c: say('UYARI', f'{name}: {snd} sesi yok')
        oc = ' '.join(d.get('open_commands', []) or [])
        if '[sound]' not in oc: say('UYARI', 'open_commands içinde açılış sesi yok')
    print(f'\nSonuç: {errs} hata, {warns} uyarı.'); return 1 if errs else 0

if __name__ == '__main__': sys.exit(main(sys.argv[1:]))
