# Elberfelder Bibel (CSV) – Typst-Satzgenerator

Dieses Repository enthält das Python-Skript und die Typst-Vorlagen, um die Neubearbeitung der **Elberfelder Übersetzung** (Christliche Schriftenverbreitung, Hückeswagen) automatisiert als druckfertiges PDF zu setzen.

## Über die Ausgabe

Die generierte Bibelausgabe basiert auf der wortgetreuen Elberfelder Übersetzung (ursprünglich 1855–1871) unter Verwendung der *Biblia Hebraica Stuttgartensia* sowie *Nestle-Aland* (28. Auflage).

* **Umfang:** 976 Seiten
  * **Altes Testament:** 39 Bücher (Seiten 1–730)
  * **Neues Testament:** 27 Bücher (Seiten 735–948)
  * **Anhang:** Tabellen zu Münzen, Gewichten, Maßen sowie zur alttestamentlichen und neutestamentlichen Geschichte (ab Seite 962)
* **Textgestaltung:**
  * Der Gottesname JHWH wird als **HERR** (in Kapitälchen) wiedergegeben.
  * Kursivdruck markiert Betonungen im Grundtext, Kleindruck kennzeichnet sprachlich notwendige Ergänzungen.
  * Ausführlicher Fußnotenapparat mit abweichenden Lesarten und Sacherklärungen.

---

## Voraussetzungen & Installation

### 1. Typst installieren
Um die generierten `.typ`-Dateien in ein PDF zu kompilieren, wird [Typst](https://typst.app/) benötigt.

* **macOS (Homebrew):**
  ```bash
  brew install typst
  ```
* **Windows (Winget):**
  ```powershell
  winget install --id Typst.Typst
  ```
* **Linux / allgemein (Cargo):**
  ```bash
  cargo install --locked typst-cli
  ```

### 2. Python-Pakete installieren
Stelle sicher, dass Python 3 installiert ist. Die benötigten Abhängigkeiten installierst du am besten in einer virtuellen Umgebung:

```bash
python -m venv .venv
source .venv/bin/activate  # Unter Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Schriftarten
Für den Satz werden folgende Schriftarten verwendet:
* **Libertinus Serif:** Wird standardmäßig mit Typst ausgeliefert und muss normalerweise nicht separat installiert werden.
* **Great Vibes:** Diese Zierschrift (z. B. für die Widmung/Titelei) ist bei [Google Fonts](https://fonts.google.com/specimen/Great+Vibes) frei verfügbar. Lade sie dort herunter und installiere sie auf deinem System – oder lege sie in einen Projektordner (z. B. `./fonts/`) und übergib den Pfad beim Kompilieren per `typst compile --font-path ./fonts ...`.

---

## Bedienung

1. **Gesamte Bibel erzeugen:**
   Starte das Python-Skript, um den gesamten Bibeltext aufzubereiten und die Typst-Dateien (sowie optional direkt das PDF) zu erstellen:

   ```
   python build-bible.py
   
   ```

2. **Einzelnes Buch erzeugen:**
   Um nur ein bestimmtes Buch zu generieren, übergib dessen Abkürzung als Argument, z. B.:

   ```
   python build-bible.py 1.Mo
   
   ```

3. **Optionale Widmung einfügen:**
   Falls das Skript eine persönliche Widmung unterstützt, kannst du diese über ein entsprechendes Argument oder eine Konfigurationsdatei übergeben, z. B.:

   ```
   python build-bible.py --widmung="Für ..."
   
   ```
