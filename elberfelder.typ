// === ZUSTANDSVARIABLEN ===
#let current-book = state("current-book", "")
#let chapter-num = state("chapter-num", 0)
#let verse-num = state("verse-num", 0)
#let show-chapter-in-header = state("show-chapter-in-header", true)
#let book-abbrs = state("book-abbrs", (:))
#let fn-counter = counter("fn-counter")
// Speichert pro Seite: (seite: (repr(body): nummer, ...))

// === ZENTRALE RAND-VARIABLEN ===
#let margin-inside = 2cm
#let margin-outside = 1.5cm

// Hilfsfunktion: Sind wir in der linken (0) oder rechten (1) Spalte?
#let get-column(x-pos, page-width, printed-page-num) = {
  let is-odd = calc.odd(printed-page-num)
  let m-left = if is-odd { margin-inside } else { margin-outside }
  let m-right = if is-odd { margin-outside } else { margin-inside }
  let split-x = m-left + (page-width - m-left - m-right) / 2
  if x-pos < split-x { 0 } else { 1 }
}

// Berechnet für eine Seite p:
// - entries: eindeutige Fußnoten [(id: 1, body: ...), (id: 2, body: ...)]
// - num-by-raw: Dictionary (raw_id -> seiten-nummer 1, 2, 1, 3, ...)
#let get-page-fns(p) = {
  let raw = query(<fn-entry>).filter(m => m.value.page == p)
  let seen = (:)        // repr(body) -> seiten-nummer
  let entries = ()      // eindeutige Einträge für den Footer
  let num-by-raw = (:)  // str(raw_id) -> seiten-nummer

  for m in raw {
    let key = repr(m.value.body)
    if key in seen {
      num-by-raw.insert(str(m.value.id), seen.at(key))
    } else {
      let next-num = entries.len() + 1
      seen.insert(key, next-num)
      num-by-raw.insert(str(m.value.id), next-num)
      entries.push((id: next-num, body: m.value.body))
    }
  }
  (entries: entries, num-by-raw: num-by-raw)
}

// === TESTAMENT-TITELSEITE ===
#let testament(title, toc-title: auto) = {
  let outline-text = if toc-title == auto { title } else { toc-title }

  page(header: none, columns: 1)[
    #v(1fr)
    #align(center)[
      // Für die Titelseite normal anzeigen (ohne Eintrag im Inhaltsverzeichnis)
      #text(size: 30pt, weight: "bold")[#title]
      // Unsichtbarer Anker nur für das Inhaltsverzeichnis & PDF-Lesezeichen
      // #place(hide[#heading(level: 1, outlined: false, bookmarked: false)[#outline-text]])
    ]
    #v(1.2fr)
  ]
  pagebreak()
}

// === BUCHTITEL ===
#let book(title, header-title: auto, abbr: none, chapters: true) = {
  let h-title = if header-title == auto { title } else { header-title }
  current-book.update(h-title)
  show-chapter-in-header.update(chapters)
  chapter-num.update(if chapters { 0 } else { 1 })
  verse-num.update(1)
  // fn-counter.update(0)

  if abbr != none {
    book-abbrs.update(d => {
      d.insert(title, abbr)
      d
    })
  }
}

// === PSALMEN-BUCHÜBERSCHRIFT (exakt 4 Zeilen hoch, oben an der Spalte automatisch -0.42em) ===
#let psalmbook(title) = {
  parbreak()
  context {
    let y = here().position().y
    let at-top = y <= 1.5cm + 5pt or title == "Erstes Buch"
    let offset = if at-top { -0.42em } else { 0pt }

    block(
      height: 3.2em + offset,
      width: 100%,
      sticky: true,
      inset: 0pt,
      above: 0pt,
      below: 0pt,
    )[
      #set par(first-line-indent: 0pt)
      #align(left)[
        #move(dy: offset)[
          #v(1fr)
          #text(size: 11pt)[#smallcaps[#title]]
          #v(0em)
        ]
      ]
    ]
  }
}

// === KAPITEL: 1-stellig im Außenrand, 2-stellig ragt 0.9em in den Text (2-Zeilen-Split, ohne wrap-it) ===
#let kap(num, col: auto, indent: true, justify-last: true, body, rest: none) = {
  chapter-num.update(num)
  verse-num.update(1)
  parbreak()
  context {
    let pos = here().position()
    let is-right = if col == "right" {
      true
    } else if col == "left" {
      false
    } else {
      get-column(pos.x, page.width, counter(page).get().first()) == 1
    }
    let is-left = not is-right

    let digits = str(num).len()
    let is-multi = digits > 1
    let intrude = if is-multi { 0.9em } else { 0pt }

    let gap-to-text = 0.12cm
    let two-lines = 22pt

    let chap-box = box(width: 1.5cm)[
      #set align(if is-left { right } else { left })
      #text(size: two-lines, weight: "bold", top-edge: "cap-height", bottom-edge: "baseline")[#num]
    ]

    let chap-dx = if is-left {
      -1.5cm - gap-to-text + intrude
    } else {
      1.5cm + gap-to-text - intrude
    }

    [#metadata((page: here().page(), col: if is-left { 0 } else { 1 }, y: pos.y, digits: digits)) <chap-pos>]

    if is-multi and rest != none {
      block(width: 100%, inset: 0pt, above: 0.4em, below: if justify-last { 0.4em } else { 0em }, breakable: false)[
        #place(
          if is-left { top + left } else { top + right },
          dx: chap-dx,
          dy: -0.5pt,
          chap-box
        )
        #pad(
          left: if is-left { intrude } else { 0pt },
          right: if is-right { intrude } else { 0pt },
          bottom: 0pt,
        )[
          #set par(justify: true, first-line-indent: 0pt, spacing: 0.4em)
          #h(0.9em)#body#if justify-last { linebreak(justify: true) }
        ]
      ]
      if not justify-last {
        [#h(0.9em)#rest]
      } else {
        rest
      }
    } else {
      // Ganzes Kapitel im block → KEIN breakable: false!
      block(width: 100%, inset: 0pt, above: 0.4em, below: 0pt)[
        #place(
          if is-left { top + left } else { top + right },
          dx: chap-dx,
          dy: -0.5pt,
          chap-box
        )
        #h(0.9em)#body
      ]
    }
  }
}

// === PSALM-KAPITEL (Fett im Lauftext, linksbündig, gleiche Größe) ===
#let psalm(num) = {
  chapter-num.update(num)
  verse-num.update(1)
  parbreak()
  block(above: 1.5em, below: 0.35em, sticky: true)[
    #set par(first-line-indent: 0pt)
    #strong[Psalm #num]
  ]
}

// === VERS-BEFEHL (misst nach dem Asterisk → kein Umbruch-Fehler am Zeilenanfang!) ===
#let verse(num: auto, inline: true) = {
  if num == auto {
    verse-num.update(n => n + 1)
  } else {
    verse-num.update(num)
  }
  if inline {
    box[\*#context {
      let n = verse-num.get()
      let c = chapter-num.get()
      let b = current-book.get()
      let pos = here().position()
      let phys-p = here().page()
      let printed-p = counter(page).get().first()
      let col = get-column(pos.x, page.width, printed-p)
      [#metadata((page: phys-p, col: col, y: pos.y - 5.2pt, label: str(n), chap: c, book: b)) <verse-note>]
    }]
  } else {
    context {
      let n = verse-num.get()
      let c = chapter-num.get()
      let b = current-book.get()
      let pos = here().position()
      let phys-p = here().page()
      let printed-p = counter(page).get().first()
      let col = get-column(pos.x, page.width, printed-p)
      [#metadata((page: phys-p, col: col, y: pos.y, label: str(n), chap: c, book: b)) <verse-note>]
    }
  }
}

// Kurzbefehl für einen Vers am Absatzanfang (ohne Asterisk)
#let vp(num: auto) = {
  parbreak()
  verse(num: num, inline: false)
}

// Spaltenumbruch mitten im Absatz, ohne den Blocksatz zu verlieren
#let cb() = {
  linebreak(justify: true)
  colbreak()
  // h(-0.9em)
}

#let sep() = {
  parbreak()
  block(above: 0.76em, below: 0.72em, width: 100%, sticky: false)[
    #align(center)[
      #line(length: 1.5em, stroke: 0.4pt + black)
    ]
  ]
}

// === HAUPTFUNKTION FÜR DAS TEMPLATE ===
#let elberfelder(body) = {
  let start-page = int(sys.inputs.at("start_page", default: "1"))
  counter(page).update(start-page)
  
  let start-even = calc.even(start-page)
  let m-in = if start-even { margin-outside } else { margin-inside }
  let m-out = if start-even { margin-inside } else { margin-outside }
  
  let verse-gap = 0.2cm // Abstand zwischen Versnummer und Fließtext
  let verse-box-w = 1.2cm

  set page(
    paper: "a5",
    margin: (top: 1.5cm, bottom: 3.6cm, inside: m-in, outside: m-out),
    columns: 1,
    header-ascent: 15%,
    footer-descent: 5%, 
    header: context {
      let book-name = current-book.get()
      let show-chap = show-chapter-in-header.get()
      let p = counter(page).get().first()
      let page-num = here().page()

      // Alle Kapitelnummern der aktuellen Seite sammeln (ohne Duplikate)
      let page-notes = query(<verse-note>).filter(m => m.value.page == page-num).map(m => m.value)
      let page-book = if page-notes.len() > 0 {
        page-notes.first().book
      } else {
        current-book.get()
      }
      let page-chaps = ()
      for n in page-notes {
        if n.chap > 0 and not page-chaps.contains(n.chap) {
          page-chaps.push(n.chap)
        }
      }

      // Falls noch kein Vers mit chap > 0 gefunden wurde, Fallback auf aktuelles Kapitel
      let chap-str = if page-chaps.len() > 0 {
        page-chaps.map(str).join(".")
      } else if chapter-num.get() > 0 {
        str(chapter-num.get())
      } else {
        ""
      }
      
      let is-odd = calc.odd(p) // Rechte Seite (1, 3, 5, ...)
      let book-and-chap = [#strong[#page-book]#if show-chap and chap-str != "" [#strong[ #chap-str]]]
      let page-num-text = [#p]

      set text(font: "Libertinus Serif", size: 9.5pt)
      grid(
        columns: if is-odd { (auto, 1fr) } else { (1fr, auto) },
        align: (left, right),
        if is-odd { page-num-text } else { book-and-chap },
        if is-odd { book-and-chap } else { page-num-text }
      )
    },
    footer: context {
      let p = here().page()
      let data = get-page-fns(p)
      if data.entries.len() > 0 {
        line(length: 30%, stroke: 0.4pt)
        v(0.3em)
        set text(font: "Libertinus Serif", size: 7pt)
        set par(leading: 0.35em, spacing: 0.25em)
        data.entries.map(e => [#strong[#e.id]~#e.body]).join([ ])
      }
    },
    foreground: context {
      let phys-p = here().page()                  // physische Seite (für query)
      let printed-p = counter(page).get().first() // echte Seitenzahl (für Ränder)
      let p-width = page.width

      // Aktuelle Ränder abhängig von gerader/ungerader ECHTER Seitenzahl
      let is-odd = calc.odd(printed-p)
      let m-left = if is-odd { margin-inside } else { margin-outside }
      let m-right = if is-odd { margin-outside } else { margin-inside }

      let page-notes = query(<verse-note>).filter(m => m.value.page == phys-p).map(m => m.value)
      
      let grouped = ()
      for n in page-notes {
        let found = false
        for i in range(grouped.len()) {
          if grouped.at(i).col == n.col and calc.abs(grouped.at(i).y - n.y) < 3pt {
            grouped.at(i).nums.push(n.label)
            found = true
            break
          }
        }
        if not found {
          grouped.push((col: n.col, y: n.y, nums: (n.label,)))
        }
      }
      
      let chaps = query(<chap-pos>).filter(m => m.value.page == phys-p).map(m => m.value)

      for g in grouped {
        let label-text = g.nums.join(".")
        let is-left = g.col == 0

        // Prüfen, ob diese Versnummer innerhalb der ersten 2 Zeilen einer Kapitelzahl liegt
        let extra-dx = 0cm
        for c in chaps {
          if c.col == g.col and g.y >= c.y - 6pt and g.y <= c.y + 15pt {
            extra-dx = if c.digits > 1 { 0.5cm } else { 0.45cm }
            break
          }
        }

        place(
          top + left,
          dx: if is-left {
            m-left - verse-gap - verse-box-w - extra-dx
          } else {
            p-width - m-right + verse-gap + extra-dx
          },
          dy: g.y,
          box(width: verse-box-w)[
            #set align(if is-left { right } else { left })
            #text(font: "Libertinus Serif", size: 8pt)[#label-text]
          ]
        )
      }
    }
  )
  set columns(gutter: 0.3cm)
  set text(font: "Libertinus Serif", size: 8pt, lang: "de", hyphenate: true, costs: (widow: 0%, orphan: 0%))
  set par(justify: true, leading: 0.4em, spacing: 0.4em, first-line-indent: (amount: 0.9em, all: false))
  // Standard-Fußnotenblock in den Spalten sicher ausblenden
  show footnote.entry: none
  set footnote.entry(separator: none, clearance: 0pt, gap: 0pt)

  show footnote: it => {
  fn-counter.step()
  context {
    let p = here().page()
    let raw-id = fn-counter.get().first()
    let data = get-page-fns(p)
    let num = data.num-by-raw.at(str(raw-id), default: 1)
    "\u{2060}"
    box(width: 0.5em, align(left)[
      #metadata((page: p, id: raw-id, body: it.body)) <fn-entry>
      #super[#num]
    ])
  }
}
  
  show "|": _ => verse() + "\u{2060}"
  // Temporärer Debug-Check: zeigt jedes echte Leerzeichen als roten Punkt
  
  if sys.inputs.at("book_title", default: none) != none [
    #align(center)[
      #block(below: 1.5em, above: 0.5em)[
        #text(size: 14pt)[
          #heading(level: 2, outlined: false, bookmarked: false)[#sys.inputs.book_title]
        ]
      ]
    ]
  ]

  columns(2, gutter: 0.3cm)[#body]
}