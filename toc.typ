#set page(
  paper: "a5",
  margin: (top: 1.5cm, bottom: 2cm, inside: 2cm, outside: 1.5cm),
  header: none,
  footer: none,
)
#set text(font: "Libertinus Serif", size: 8.5pt, lang: "de")

#let entries = json("toc.json")

#align(center)[
  #block(below: 1.5em, above: 0.5em)[
    #text(font: "Libertinus Serif", size: 16pt, weight: "bold")[Inhalt]
  ]
]

#let toc-section(heading-text, items) = {
  v(2em, weak: true)
  strong[#heading-text]
  v(0.75em)

  // Block-Abstand zwischen den einzelnen grid-Zeilen reduzieren
  set block(spacing: 0.7em)
  set par(leading: 0.3em)

  for e in items{
    let display-title = if e.abbr != none {
      [#e.title (#e.abbr)]
    } else {
      [#e.title]
    }

    grid(
      columns: (auto, 1fr, auto),
      gutter: 0.3em,
      display-title,
      box(width: 1fr, repeat[ . ]),
      str(e.page),
    )
  }
}

#toc-section("Altes Testament", entries.filter(x => x.testament == "AT"))
#toc-section("Neues Testament", entries.filter(x => x.testament == "NT"))
#toc-section("Anhang", entries.filter(x => x.testament == "ANHANG" and x.level == 2))