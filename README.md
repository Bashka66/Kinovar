# Kinovar

M3U-Mediathek für Android TV, Fire TV und Windows: Live-TV, Filme, Serien, Radio, Mediatheken, YouTube, Aufnahmen und Archiv. Deutsch, English, Русский.

- **Android TV / Fire TV:** [Kinovar.apk](https://github.com/Bashka66/Kinovar/raw/HEAD/Kinovar.apk)
- **Windows 10/11:** Setup unter [Releases](https://github.com/Bashka66/Kinovar/releases/latest)

Neue Fassungen lädt Kinovar selbst und fragt vor dem Installieren.

`playlisten.json` enthält die Auswahl unter „Fertige Listen“. Sie wird täglich vom Playlist-Bot erneuert (`bot/playlisten.py`, Ablauf unter Actions): Er sammelt frei empfangbare Listen von Free-TV/IPTV und kodinerds, testet Stichproben der Sender und blendet tote Listen aus. Eigene Listen für die Auswahl kommen nach `bot/eigene.json` (gleiche Felder: id, name, info, url). `update.json` und `update.sig` gehören zusammen und dürfen nicht von Hand geändert werden.

Kinovar enthält selbst keine Sender. Die Listen stammen von freien Projekten.
