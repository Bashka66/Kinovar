#!/usr/bin/env python3
"""Playlist-Bot für Kinovar.

Sucht Listen bei vertrauenswürdigen Quellen, lädt sie, testet eine Stichprobe der Sender
und schreibt playlisten.json neu. Läuft täglich als GitHub-Action, siehe .github/workflows/playlisten.yml.

Quellen sind bewusst nur kuratierte Sammlungen frei empfangbarer Sender (Free-TV/IPTV, kodinerds).
Offene Suche im Netz findet vor allem Listen ohne Senderechte, die gehören nicht in Kinovar.
Aufruf: python3 bot/playlisten.py [--ohne-test] [--handbuch bot/eigene.json]
"""
import concurrent.futures as cf, datetime, json, os, random, re, sys, urllib.request

HIER = os.path.dirname(os.path.abspath(__file__)); WURZEL = os.path.dirname(HIER)
AUS = os.path.join(WURZEL, 'playlisten.json'); STAND = os.path.join(HIER, 'stand.json')
FT = 'https://raw.githubusercontent.com/Free-TV/IPTV/master/'
KN = 'https://raw.githubusercontent.com/jnk22/kodinerds-iptv/master/iptv/'
# Russland und Belarus: Staatssender unter EU-Sanktionen, deshalb nicht in der Auswahl
AUSGESCHLOSSEN = {'russia', 'belarus'}
STICHPROBE, NEU_TAGE = 20, 14
UA = {'User-Agent': 'Kinovar-Playlist-Bot (+https://github.com/Bashka66/Kinovar)'}

FEST = [
    ('de-haupt', KN + 'clean/clean_tv_main.m3u', 'de', 'DE', 0,
     {'de': 'Deutschland: Hauptsender', 'en': 'Germany: main channels', 'ru': 'Германия: основные каналы'},
     {'de': 'Das Erste, ZDF, arte und weitere. Guter Einstieg.', 'en': 'Das Erste, ZDF, arte and more. A good start.', 'ru': 'Das Erste, ZDF, arte и другие. Хорошо для начала.'}),
    ('de-alle', KN + 'kodi/kodi_tv.m3u', 'de', 'DE', 1,
     {'de': 'Deutschland: alle Sender', 'en': 'Germany: all channels', 'ru': 'Германия: все каналы'},
     {'de': 'Auch regional, lokal und Shopping', 'en': 'Including regional, local and shopping', 'ru': 'С региональными, местными и магазинами'}),
    ('de-radio', KN + 'kodi/kodi_radio.m3u', 'de', 'DE', 2,
     {'de': 'Deutschland: Radio', 'en': 'Germany: radio', 'ru': 'Германия: радио'}, {}),
    ('welt', FT + 'playlist.m3u8', '', '', 3,
     {'de': 'Weltweit: alle Länder', 'en': 'Worldwide: all countries', 'ru': 'Весь мир: все страны'},
     {'de': 'Mit TV-Programm', 'en': 'With programme guide', 'ru': 'С телепрограммой'}),
]
THEMEN = {  # Sonderlisten von Free-TV
    'zz_news_en': ({'de': 'Nachrichten auf Englisch', 'en': 'News in English', 'ru': 'Новости на английском'}, 'en'),
    'zz_movies': ({'de': 'Filmsender', 'en': 'Movie channels', 'ru': 'Киноканалы'}, ''),
    'zz_documentaries_en': ({'de': 'Dokus auf Englisch', 'en': 'Documentaries in English', 'ru': 'Документальные на английском'}, 'en'),
    'zz_documentaries_ar': ({'de': 'Dokus auf Arabisch', 'en': 'Documentaries in Arabic', 'ru': 'Документальные на арабском'}, 'ar'),
}
SPRACHE = {'DE': 'de', 'AT': 'de', 'CH': 'de', 'LU': 'de', 'GB': 'en', 'US': 'en', 'IE': 'en', 'CA': 'en', 'AU': 'en', 'NZ': 'en',
           'KZ': 'ru', 'KG': 'ru', 'UZ': 'ru', 'AZ': 'ru', 'AM': 'ru', 'GE': 'ru', 'MD': 'ru', 'LV': 'ru', 'EE': 'ru'}
LAND_DE = {'Germany': 'Deutschland', 'Austria': 'Österreich', 'Switzerland': 'Schweiz', 'United Kingdom': 'Großbritannien', 'Uk': 'Großbritannien',
           'Usa': 'USA', 'Poland': 'Polen', 'Turkey': 'Türkei', 'Italy': 'Italien', 'Spain': 'Spanien', 'France': 'Frankreich', 'Kazakhstan': 'Kasachstan', 'Ukraine': 'Ukraine'}


def holen(url, n=8 << 20, t=25):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=t) as r:
        return r.status, r.headers.get('Content-Type', ''), r.read(n)


def sender(text):
    """Einträge einer M3U: (Name, Adresse, Gruppe)."""
    l, name, gruppe = [], '', ''
    for z in text.splitlines():
        z = z.strip()
        if z.startswith('#EXTINF'):
            name = z.rsplit(',', 1)[-1].strip(); m = re.search(r'group-title="([^"]*)"', z); gruppe = m.group(1) if m else ''
        elif z and not z.startswith('#'):
            l.append((name, z, gruppe)); name = ''
    return l


def lebt(url):
    """Antwortet der Sender? Liest nur den Anfang."""
    try:
        s, ct, b = holen(url, 4096, 8)
        return s == 200 and (b[:7] == b'#EXTM3U' or b[:1] == b'\x47' or b'<MPD' in b[:400] or re.search(r'video|audio|mpegurl|octet', ct, re.I) is not None)
    except Exception:
        return False


def pruefen(liste, ohne_test):
    if ohne_test: return None
    probe = [s for s in liste if 'Ⓖ' not in s[0] and s[1].startswith('http')]  # Ⓖ: nur im Herkunftsland empfangbar, von GitHub aus nicht prüfbar
    if len(probe) < 3: return None
    probe = random.Random(len(liste)).sample(probe, min(STICHPROBE, len(probe)))
    with cf.ThreadPoolExecutor(16) as ex: ok = sum(ex.map(lambda s: lebt(s[1]), probe))
    return round(100 * ok / len(probe))


def kandidaten():
    k = [dict(id=i, url=u, lang=la, land=c, rang=r, name=n, info=inf) for i, u, la, c, r, n, inf in FEST]
    try:
        gruppen = {}
        for _, _, g in sender(holen(FT + 'playlist.m3u8')[2].decode('utf-8', 'replace')): gruppen[g] = gruppen.get(g, 0) + 1
    except Exception as e:
        print('Free-TV nicht erreichbar:', e); gruppen = {}
    try: import pycountry, gettext
    except ImportError: pycountry = None
    for g in sorted(gruppen):
        slug = re.sub(r'[^a-z0-9]+', '_', g.lower()).strip('_')
        if not slug or slug in AUSGESCHLOSSEN: continue
        land, namen = '', {'de': LAND_DE.get(g, g), 'en': g, 'ru': g}
        if pycountry:
            try:
                c = pycountry.countries.search_fuzzy({'Uk': 'United Kingdom', 'Usa': 'United States'}.get(g, g))[0]; land = c.alpha_2
                for sp in ('de', 'ru'):
                    try: namen[sp] = gettext.translation('iso3166-1', pycountry.LOCALES_DIR, languages=[sp]).gettext(c.name)
                    except Exception: pass
                if g in LAND_DE: namen['de'] = LAND_DE[g]
            except LookupError: pass
        if land in ('RU', 'BY'): continue
        k.append(dict(id='ft-' + slug, url=FT + 'playlists/playlist_' + slug + '.m3u8', lang=SPRACHE.get(land, ''), land=land, rang=10, name=namen, info={}))
    for slug, (n, la) in THEMEN.items():
        k.append(dict(id='ft-' + slug, url=FT + 'playlists/playlist_' + slug + '.m3u8', lang=la, land='', rang=5, name=n, info={}))
    return k


def eigene(pfad):
    """Von Hand gepflegte Listen: bot/eigene.json, gleiche Felder wie playlisten.json."""
    if not pfad or not os.path.exists(pfad): return []
    return [dict(rang=4, lang='', land='', info={}, **o) for o in json.load(open(pfad, encoding='utf-8'))]


def main():
    ohne_test = '--ohne-test' in sys.argv
    hb = sys.argv[sys.argv.index('--handbuch') + 1] if '--handbuch' in sys.argv else os.path.join(HIER, 'eigene.json')
    heute = datetime.date.today().isoformat()
    stand = json.load(open(STAND)) if os.path.exists(STAND) else {}
    erster = not stand  # beim allerersten Lauf ist nichts neu
    aus, bericht = [], []
    alle = eigene(hb) + kandidaten()
    def eins(k):
        try:
            s, _, b = holen(k['url']); t = b.decode('utf-8', 'replace')
            if s != 200 or '#EXTINF' not in t: raise ValueError('keine Playlist')
            l = sender(t); return k, l, ('url-tvg=' in t[:3000] or 'x-tvg-url=' in t[:3000]), pruefen(l, ohne_test), None
        except Exception as e: return k, [], False, None, str(e)[:120]
    with cf.ThreadPoolExecutor(6) as ex: erg = list(ex.map(eins, alle))
    for k, l, epg, ok, fehler in erg:
        st = stand.setdefault(k['id'], {'seit': '2000-01-01' if erster else heute, 'fehlschlaege': 0})
        if fehler or len(l) < 3:
            st['fehlschlaege'] += 1; bericht.append(f"{k['id']}: nicht erreichbar ({fehler or 'zu wenige Sender'}), {st['fehlschlaege']}. Mal")
            # Drei Fehlschläge in Folge: raus. Vorher bleibt die letzte gute Fassung stehen.
            if st['fehlschlaege'] < 3 and st.get('zuletzt'): aus.append(st['zuletzt'])
            continue
        st['fehlschlaege'] = 0
        if ok is not None and ok < 10:
            bericht.append(f"{k['id']}: nur {ok} % der Stichprobe erreichbar, ausgeblendet"); continue
        o = {'id': k['id'], 'name': k['name'], 'info': k['info'] or {}, 'url': k['url'], 'count': len(l), 'epg': epg, 'lang': k['lang'], 'land': k['land'], 'rang': k['rang'], 'geprueft': heute}
        if ok is not None: o['ok'] = ok
        if (datetime.date.fromisoformat(heute) - datetime.date.fromisoformat(st['seit'])).days < NEU_TAGE and k['rang'] >= 10: o['neu'] = True
        st['zuletzt'] = o; aus.append(o)
        bericht.append(f"{k['id']}: {len(l)} Sender" + (f", {ok} % erreichbar" if ok is not None else '') + (', mit Programm' if epg else ''))
    aus.sort(key=lambda o: (o['rang'], o['name'].get('de', '')))
    for o in aus: o.pop('rang', None)
    if len(aus) < 4: sys.exit('Zu wenige Listen gefunden, alte Auswahl bleibt stehen.')
    json.dump(aus, open(AUS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); open(AUS, 'a').write('\n')
    json.dump(stand, open(STAND, 'w', encoding='utf-8'), ensure_ascii=False, indent=1, sort_keys=True)
    print('\n'.join(bericht)); print(f'{len(aus)} Listen geschrieben')


if __name__ == '__main__':
    main()
