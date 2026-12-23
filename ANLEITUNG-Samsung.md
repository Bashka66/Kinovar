# Kinovar auf einem Samsung-Fernseher installieren

Kinovar für Samsung läuft auf Fernsehern mit Tizen 4 oder neuer (Geräte ab 2018).
Die App kommt nicht aus dem Samsung-Store, sondern einmalig vom PC aus auf den Fernseher.
PC und Fernseher müssen im selben Heimnetz sein.

## 1. Fernseher in den Entwicklermodus schalten

1. Am Fernseher die Smart-Hub-Leiste öffnen und **Apps** wählen.
2. In der Apps-Ansicht auf der Fernbedienung nacheinander **1 2 3 4 5** drücken
   (ohne Zifferntasten: die Zahlen über die Bildschirmtastatur eingeben).
3. Im Fenster **Developer mode** auf **On** stellen.
4. Als **Host PC IP** die IP-Adresse des PCs eintragen (am PC: `ipconfig` in der Eingabeaufforderung, Zeile „IPv4-Adresse“).
5. **OK** und den Fernseher neu starten (Strom einmal ganz trennen oder lange die Ein/Aus-Taste drücken).

Oben in der Apps-Ansicht steht danach „Develop Mode“.

## 2. Kinovar aufspielen

1. Am PC den **TizenBrew Installer** laden: https://github.com/reisxd/TizenBrewInstaller/releases/latest
2. `Kinovar-Samsung.wgt` aus diesem Repository laden.
3. Im Installer den Fernseher über seine IP-Adresse verbinden
   (steht am Fernseher unter Einstellungen → Allgemein → Netzwerk → Netzwerkstatus).
4. Im Installer die Installation aus einer WGT-Datei wählen und `Kinovar-Samsung.wgt` angeben.
5. Bei Fernsehern ab 2023 (Tizen 7 und neuer) fragt der Installer nach einem Samsung-Konto. Damit erzeugt er das
   Zertifikat, mit dem der Fernseher die App annimmt.

Kinovar erscheint danach in der Apps-Leiste.

## Was auf Samsung geht und was nicht

Geht: Live-TV mit allen Playlists (M3U, Xtream, fertige Listen), Favoriten, Start im letzten Sender,
Senderliste in Zehnerschritten, TV-Programm, Archiv und Zurückspulen über den Anbieter (z. B. Edem, 4 Tage),
Filme und Serien aus der Playlist, einfacher Modus, Deutsch, Englisch, Russisch.

Fehlt: Mediathek und TV-Browser, Deutsche Mediathek, YouTube, Lampa, Aufnahmen, eigener Zeitpuffer,
Handy als Fernbedienung. Zurückspulen geht nur bei Sendern mit Archiv beim Anbieter.

## Neue Version

Unter **Einstellungen → Über Kinovar → Nach Updates suchen** zeigt Kinovar, ob es eine neue Version gibt.
Eingespielt wird sie wie oben mit dem TizenBrew Installer, über die vorhandene App. Muss die alte App vorher entfernt werden, gehen Playlists und Favoriten verloren.
