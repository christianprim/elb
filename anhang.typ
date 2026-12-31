#import "elberfelder.typ": margin-inside, margin-outside

#let start-page = int(sys.inputs.at("start_page", default: "1"))
#counter(page).update(start-page)

#let start-even = calc.even(start-page)
#let m-in = if start-even { margin-outside } else { margin-inside }
#let m-out = if start-even { margin-inside } else { margin-outside }

#page(
  paper: "a5",
  margin: (top: 1.5cm, bottom: 1.5cm, inside: m-in, outside: m-out),
  header: context {
    set text(font: "Libertinus Serif", size: 9.5pt)
    let current-page = here().page()
    let p = counter(page).get().first()
    let is-odd = calc.odd(p)

    // 1. Prüfen, ob auf DIESER Seite ein heading(level: 2) beginnt
    let headings-on-page = query(heading.where(level: 2)).filter(
      h => h.location().page() == current-page
    )

    // 2. Falls ja: Kopfzeile bleibt leer (bzw. nur Seitenzahl). Falls nein: letztes Kapitel davor holen.
    let title = if headings-on-page.len() > 0 {
      []
    } else {
      let prev-headings = query(
        selector(heading.where(level: 2)).before(here())
      )
      if prev-headings.len() > 0 {
        let last-h = prev-headings.last()
        // Prüfen, ob direkt nach dieser Überschrift ein <header-title> auf derselben Seite existiert
        let short-titles = query(
          selector(<header-title>).after(last-h.location())
        ).filter(m => m.location().page() == last-h.location().page())

        if short-titles.len() > 0 {
          short-titles.first().value
        } else {
          last-h.body
        }
      } else {
        []
      }
    }

    grid(
      columns: if is-odd { (auto, 1fr) } else { (1fr, auto) },
      align: (left, right),
      if is-odd { str(p) } else { strong[#title] },
      if is-odd { strong[#title] } else { str(p) },
    )
  }
)[
  #align(center)[
    #block(below: 1.2em, above: 0.5em)[
      #text(font: "Libertinus Serif", size: 12pt, weight: "bold")[
        #heading(level: 2, outlined: false, bookmarked: false)[Worterklärungen]
        #context [#metadata((title: "Worterklärungen", page: here().page())) <anhang-entry>]
      ]
    ]
  ]

  #set text(font: "Libertinus Serif", size: 8pt)
  #set par(leading: 0.4em, spacing: 0.55em, justify: true)

  #let glossar-data = json("glossar.json")

  #for entry in glossar-data [
    #block(breakable: true, below: 0.55em)[
      #{
        let deg = if entry.mark [#sym.space.thin°] else []
        // In Segmente aus Wort / Trennzeichen zerlegen
        let tokens = entry.display.matches(regex("[^ ,;]+|[ ,;]+"))
        for t in tokens {
          let s = t.text
          if s == "Plural" {
            [Plural]
          } else if s.match(regex("^[ ,;]+$")) != none {
            // Leerzeichen und Kommas normal ausgeben
            emph(s)
          } else {
            // Wort kursiv + aufrechtes Gradzeichen (außerhalb von emph)
            emph(s) + deg
          }
        }
      }#if entry.info != "" [ \[#entry.info\]:] else [#emph[:]] #entry.text.replace("➡", "→")
      #v(1em)
    ]
  ]
  
  #pagebreak()
  
  #align(center)[
    #block(below: 1em, above: 0.5em)[
      #text(font: "Libertinus Serif", size: 12pt, weight: "bold")[
        #heading(level: 2, outlined: false, bookmarked: false)[Münzen, Gewichte, Maße]
        #context [#metadata((title: "Münzen, Gewichte, Maße", page: here().page())) <anhang-entry>]
      ]
    ]
  ]
  
  Da es im Altertum in den verschiedenen Ländern und Epochen keine einheitlichen Münz- und Maßsysteme gab, ist es nicht einfach, die genauen Werte und Maße festzustellen.  

  #v(.75em)
  #strong[Münzen]

  #grid(
    columns: (4cm, auto),
    gutter: .6em,
    [_Sekel_], [ca. 12 g],
    [_Darike_], [20 Sekel (persische Goldmünze)], 
    [_Scherflein_ (Lepton)], [1/2 Quadrans (die kleinste Münze)], 
    [_Cent_ (Quadrans)], [1/4 As], 
    [_As_ (Assarion)], [1/16 Denar], 
    [_Drachme_], [1/4 Sekel; ca. 3/4 Denar], 
    [_Denar_], [ca. 1,3 Drachmen], 
    [_Stater_], [4 Drachmen]
  )
   
  Hinweis: Der Tagesverdienst eines Arbeiters betrug zur Zeit des Neuen Testaments einen Denar (Matthäus 20,2).  
  
  #v(.75em)
  #strong[Gewichte]
  
  #grid(
    columns: (4cm, 2cm, auto),
    gutter: .6em,
    [_Gera_], [ca. 0,6 g], [(1/20 Sekel)], 
    [_Beka_], [ca. 6 g], [(1/2 Sekel)], 
    [_Sekel_], [ca. 12 g], [(1/50 Mine)], 
    [_Pfund_], [ca. 330 g], [(griech. Litra)], 
    [_Mine_], [ca. 570 g], [(1/60 Talent)], 
    [_Talent_], [ca. 34,3 kg]
  )
   
  #v(.75em)
  #strong[Längenmaße]
  
  #grid(
    columns: (4cm, 2cm, auto),
    gutter: .6em,
    [_Fingerbreit_], [ca. 1,9 cm], [(1/4 Handbreit)], 
    [_Handbreit_], [ca. 7,7 cm], [(4 Finger)], 
    [_Spanne_], [ca. 23 cm], [(3 Handbreit)], 
    [_Elle_], [ca. 46 cm], [(2 Spannen);],
    [], grid.cell(colspan: 2)[nach anderer Berechnung ca. 55 cm], 
    [_Faden_], [ca. 185 cm], [(4 Ellen)],
    [_Rute_], [ca. 276 cm], [(6 Ellen)], 
    [_Stadion_], [ca. 185 m], [(100 Faden)], 
    [_Meile_], [ca. 1500 m]
  )

  #v(.75em)
  #strong[Hohlmaße]
   
  #grid(
    columns: (4cm, 2cm, auto),
    gutter: .6em,
    [_Log_], [ca. 0,54 l], [(oder 0,3 l: 1/12 Hin)], 
    [_Chönix_], [ca. 1,1 l], [],
    [_Kab_], [ca. 2,1 l], [(oder 1,2 l: 4 Log)], 
    [_Gomer_], [ca. 4 l], [(1/10 Epha)],
    [_Zehntel_], [wie _Gomer_], [], 
    [_Hin_], [ca. 6,5 l], [(oder 3,7 l: 1/6 Bat)], 
    [_Maß_], [ca. 13 l], [(griech. Saton; Mt 13,33; Lk 13,21)], 
    [_Scheffel_], [ca. 13 l], [(1/3 Epha; griech. Modios)], 
    [_Epha_], [ca. 39,3 l], [(oder 22 l: 1/10 Homer)], 
    [_Bat_], [wie _Epha_], [], 
    [_Maß_], [wie _Epha_], [(griech. Metretes; Joh 2,6)], 
    [_Letech_], [ca. 196,5 l], [(oder 110 Liter: 1/2 Homer)], 
    [_Homer_], [ca. 393 l], [(oder 220 l)],
    [_Kor_], [wie _Homer_]
  )

  #pagebreak()
  #align(center)[
    #block(below: 1.5em, above: 0.5em)[
      #text(font: "Libertinus Serif", size: 12pt, weight: "bold")[
        #heading(level: 2, outlined: false, bookmarked: false)[Tabellen zur alttestamentlichen Geschichte]
        #metadata("Alttestamentliche Geschichte") <header-title>
        #context [#metadata((title: "Tabellen zur alttestamentlichen Geschichte", page: here().page())) <anhang-entry>]
      ]
    ]
  ]
  
  #v(1em)
  #strong[Monats- und Festkalender Israels]
 
  #let cols=(auto, auto, auto, auto, 1fr)
  #grid(
    columns: cols,
    inset: .4em,
    align: horizon,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols.len() - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    [#v(.25em)Monatsname#v(.25em)], [entspricht], [Bibelstelle], [Tag], [Fest],
    [1. Abib (Nisan)], [März/April], [5\. Mo 16,1], [14\.], [Passah],
    [],[],[],[15\.- 21.], [Fest der ungesäuerten Brote],
    [], [], [], [], [Tag nach dem Sabbat:\ Erstlingsgarbe],
    [2. Siw (Ijjar)], [April/Mai], [1\. Kön 6,1], [], [], 
    [3. Siwan], [Mai/Juni], [Est 8,9], [6\.], [Fest der Wochen],
    [4. Tammuz], [Juni/Juli], [], [], [], 
    [5. Aw/Ab], [Juli/Aug.], [], [], [],
    [6. Elul], [Aug./Sept.], [Neh 6,15], [], [],
    [7. Ethanim (Tischri)], [Sept./Okt.], [1\. Kön 8,2], [1.], [Fest des Posaunenhalls\ (Neujahr)], 
    [], [], [], [10\.], [Versöhnungstag],
    [], [], [], [15\.- 21.], [Laubhüttenfest], 
    [8. Bul (Marcheschwan)], [Okt./Nov.], [1\. Kön 6,38], [],[], 
    [9. Kislew], [Nov./Dez.], [Neh 1,12], [5\.], [Tempelweihe/Chanukka], 
    [10. Tewet/Tebet], [Dez./Jan], [Est 2,16], [], [], 
    [11. Schewat/Sebet], [Jan./Febr.], [Sach 1,7], [], [], 
    [12. Adar], [Febr./März], [Est 9,21], [14\. / 15.], [Purim]
  )
  
  #v(1fr)
  #strong[Von Abraham bis zur Königsherrschaft Salomos]
  
  #let cols=(1.5fr, 1fr, 1fr)
  #grid(
    columns: cols,
    inset: .4em,
    align: horizon,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols.len() - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    [#v(.25em)Person/Ereignis#v(.25em)], [Zeit (vC)], [Bibelstellen],
    [Abraham], [2166–1991], [1\. Mo 21,5; 25,7],
    [Isaak], [2066–1886], [1\. Mo 21,5; 35,28], 
    [Jakob], [2006–1859], [1\. Mo 25,26; 47,28],
    [Jakobs Zug nach Ägypten], [1876], [1\. Mo 47,9; Gal 3,17], 
    [Mose], [1526–1406], [5. Mo 34,7], 
    [Israels Auszug aus Ägypten], [1446], [2\. Mo 12,40; Apg 7,30], 
    [Israels Einzug in Kanaan], [1406], [1\. Kön 6,1], 
    [Richterzeit], [ca. 1395–1051], [vgl. Ri 11,26], 
    [Saul], [1051–1011], [], 
    [David], [1011–971], [],
    [Salomo], [971–931], [], 
    [Beginn des Tempelbaus], [967/966], [1\. Kön 6,1], 
    [Reichsteilung], [931]        
  )
  
  #pagebreak()

  #v(1em)
  #strong[Das geteilte Reich]
  #v(.6em)
  
  #let cols=5
  #grid(
    columns: cols,
    inset: .4em,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    grid.cell(colspan: 2)[#v(.25em)Könige von Israel#v(.25em)], grid.cell(colspan: 2)[#v(.25em)Könige von Juda#v(.25em)], [#v(.25em)andere Reiche#v(.25em)],
    [Jerobeam I.], [931–910], [Rehabeam], [931–913], [ca. 926 Sisak \[Scheschonk\] (Ägypten)], 
    [Nadab], [910–909], [Abija(m)], [913–911], [],
    [Baesa], [909–886], [Asa], [911–870], [ca. 900 Ben-Hadad I. (Syrien)], 
    [Ela], [886–885], [], [], [], 
    [Simri], [885], [], [], [],
    [Omri], [885–874], [], [], [], 
    [Ahab], [874–853], [Josaphat], [870–845\*], [], 
    [Ahasja], [853–852], [], [], [859–824 Salmaneser III.\ \[Salmanassar\] (Assyrien)], 
    [Joram], [852–841], [Joram], [848–841\*], [], 
    [Jehu], [841–814], [Ahasja], [841], [], 
    [], [], [Athalja], [841–835], [845–801 Hasael (Syrien)], 
    [Joahas], [814–798], [Joas], [835–796], [],
    [Joas], [798–782\*], [Amazja], [796–767\*], [796–770 Ben-Hadad III. (Syrien)], 
    [Jerobeam II.], [793–753\*], [Asarja\ (Ussija)], [791–740\*], [],
    [Sekarja], [753–752], [], [], [], 
    [Sallum], [752], [], [], [],
    [Menachem], [752–742], [Jotham], [751–735\*], [745–727 Tiglat-Pileser III.\ oder Pul (Assyrien)], 
    [Pekachja], [742–740], [], [], [], 
    [Pekach], [740–732\*\ (752–732)], [Ahas], [735–716\*\ (742–726)], [727–722 Salmaneser V.\ \[Salmanassar\] (Assyrien)], 
    [Hosea], [732–722], [Hiskia], [726–697\*], [722–705 Sargon II. (Assyrien)], 
    grid.cell(colspan: 3)[_722/721: Assyr. Gefangenschaft_], [], [722–703 Merodak-Baladan (Babel)], 
    [], [], [Manasse], [697–642], [704–681 Sanherib (Assyrien)], 
    [], [], [Amon], [642–640], [680–669 Esar-Haddon (Assyrien)], 
    [], [], [], [], [669–631 Osnappar \[Assurbanipal\] (Assyrien)], 
    [], [], [Josia], [640–609], [609–594 Neko (Ägypten)], 
    [], [], [Joahas], [609], [605–562 Nebukadnezar (Babel)], 
    [], [], [Jojakim], [609–598], [_605 1. Wegführung nach Babel_], 
    [], [], [Jojakin], [598–597], [_597 2. Wegführung nach Babel_], 
    [], [],  [], [], [588–569 Hophra (Ägypten)],
    [], [], [Zedekia], [597–586], [_586 3. Wegführung nach Babel_], 
    [], [], [], [], [_586 Zerstörung Jerusalems_], 
    [], [], [], [], [562–560 Ewil-Merodak (Babel)], 
    [], [], [], [], [\[555–539 Nabonid\] (Babel)], 
    [], [], [], [], [551–539 Belsazar (Babel)]
  )   
  
  #v(1fr)

  \* = Gleichzeitige Herrschaft mit dem Vorgänger bzw. Nachfolger.
  #v(-.3em)
  ( ) = Jahreszahlen in runden Klammern geben alternative Berechnungen wieder. 
  #v(-.3em)
  \[ \] = Außerbiblische Namen stehen in eckigen Klammern.  
  #pagebreak()
  
  #v(1em)
  #strong[Nach dem Exil]
  #v(.6em)
  
  #let cols=2
  #grid(
    columns: cols,
    inset: .4em,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    [#v(.25em)Judäa#v(.25em)], [#v(.25em)Persien#v(.25em)],
    [], [559–529 Kores \[Kyros\]],
    [], [539 Eroberung Babels durch die Perser], 
    [538 Erlass d. Kores; Rückkehr d. Juden (Esra 1,1.2)], [], 
    [537–510 Serubbabel Statthalter], [529–523 Ahasveros \[Kambyses II.\] (Esra 4,6)], 
    [536 Beginn des Tempelbaus (Esra 3,8)], [],
    [], [523 –522 Artasasta\ \[Smerdis/Bardiya; ein Usurpator\] (Esra 4,7)], 
    [520 Haggai und Sacharja (Hag 1,1; Sach 1,1)], [522–485 Darius I. der Große\ \[Hystaspis\] (Esra 4,5)],
    [516 Tempelbau beendet (Esra 6,15)], [], 
    [], [485–464 Ahasveros \[Xerxes I.\] (Est 1,1)], 
    [], [Esther wird Königin], 
    [458 Esras Rückkehr (Esra 7,1.8)], [464–424 Artasasta\ \[Artaxerxes I. Langhand\] (Esra 7,1)], 
    [458–440 Esra Statthalter], [], 
    [445 Nehemias Rückkehr (Neh 2,1)], [], 
    [445–415 Nehemia Statthalter], [],
    [], [\[424–423 Xerxes II.\]],
    [], [423–404 Darius II. (Neh 12,22)],
    [], [\[404–358 Artaxerxes II.\]]
  )   

  #v(1fr)
  #strong[Propheten Israels]
  #v(.6em)
  
  #let cols=(1fr, 1fr, 2fr)
  #grid(
    columns: cols,
    inset: .4em,
    align: horizon,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols.len() - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    [#v(0.25em)Prophet#v(0.25em)], [Zeit], [Könige],
    [Joel], [9. oder 5. Jh.?], [], 
    [Obadja], [9. oder 6. Jh.?], [],
    [Jona], [800–790], [], 
    [Jesaja], [767–697], [Ussija, Jotham, Ahas, Hiskia], 
    [Amos], [765–750], [Ussija, Jerobeam II.], 
    [Hosea], [760–720], [Ussija, Jotham, Ahas, Hiskia, Jerobeam II.], 
    [Micha], [750–700], [Jotham, Ahas, Hiskia], 
    [Nahum], [660–610], [],
    [Zephanja], [635–610], [Josia], 
    [Jeremia], [627–586], [Josia, Joahas, Jojakim, Jojakin, Zedekia],
    [Daniel], [605–536], [Babylonische Gefangenschaft], 
    [Habakuk], [um 600], [],
    [Hesekiel], [593–571], [Babylonische Gefangenschaft], 
    [Haggai], [520], [], 
    [Sacharja], [520–480], [], 
    [Maleachi], [450–425]        
  )

  #pagebreak()
  #align(center)[
    #block(below: 1.5em, above: 0.5em)[
      #text(font: "Libertinus Serif", size: 12pt, weight: "bold")[
        #heading(level: 2, outlined: false, bookmarked: false)[Tabelle zur neutestamentlichen Geschichte]
        #context [#metadata((title: "Tabelle zur neutestamentlichen Geschichte", page: here().page())) <anhang-entry>]
      ]
    ]
  ]

  #let cols=4
  #grid(
    columns: cols,
    inset: .35em,
    stroke: (x, y) => (
      left: if x > 0 { .5pt + black } else { none },
      right: if x < cols - 1 { .5pt + black } else { none },
      top: .5pt + black,
      bottom: .5pt + black,
    ),
    [#v(.25em)Biblisches Ereignis#v(.25em)], [#v(.25em)Zeit#v(.25em)], [#v(.25em)Palästina#v(.25em)], [#v(.25em)Rom#v(.25em)],
    [Geburt Christi], [um 5 vC], [Herodes d. Große 37–4 vC], [Augustus\ 31 vC - 14 nC], 
    [], [], [Archelaus 4 vC–6 nC], [],
    [Kreuzigung Christi], [um 30 nC], [Herodes Antipas 4vC–39 nC], [Tiberius 14–37], 
    [Bekehrung von Paulus], [um 36], [Pilatus Statthalter 26–36], [\[Caligula 37–41\]], 
    [1\. Missionsreise von Paulus], [46–49], [Herodes Agrippa I. 41–44], [Klaudius 41–54], 
    [_Jakobusbrief_], [um 45?], [], [], 
    [„Konzil“ in Jerusalem], [um 50], [], [],
    [2\. Missionsreise von Paulus], [51–54], [], [], 
    [_1\. Thessalonicherbrief_], [um 52], [], [], 
    [_2\. Thessalonicherbrief_], [um 52], [], [],
    [_Galaterbrief?_], [um 52], [Herodes Agrippa II. 53–90], [], 
    [_Markusevangelium_], [55–70], [], [], 
    [_Lukasevangelium_], [55–60], [], [], 
    [3\. Missionsreise von Paulus], [54–58], [Felix Statthalter 55–60], [\[Nero 54–68\]], 
    [_1\. Korintherbrief_], [um 57], [], [],
    [_2\. Korintherbrief_], [um 57], [], [], 
    [_Galaterbrief?_], [um 57/58], [], [], 
    [_Römerbrief_], [um 58], [], [],
    [Paulus' Gefangennahme], [um 58], [], [], 
    [Gefangenschaft in Cäsarea], [58–60], [], [], 
    [Reise nach Rom], [um 60/61], [Festus Statthalter 60–62], [], 
    [1\. Gefangenschaft in Rom], [61–63], [], [], 
    [_Epheserbrief_], [um 61/62], [], [], 
    [_Kolosserbrief_], [um 61/62], [], [], 
    [_Philemonbrief_], [um 61/62], [], [], 
    [_Philipperbrief_], [um 63], [], [], 
    [_1\. Petrusbrief_], [60–64], [], [], 
    [_2\. Petrusbrief_], [um 64], [], [],
    [_Hebräerbrief_], [60–70], [], [], 
    [_Matthäusevangelium_], [60–70], [], [], 
    [_Apostelgeschichte_], [um 63], [], [], 
    [Freilassung von Paulus], [um 63], [], [], 
    [_1\. Timotheusbrief_], [um 63/64], [], [], 
    [_Titusbrief_], [um 63/64], [], [], 
    [2\. Gefangenschaft in Rom], [um 66/67], [], [], 
    [_2\. Timotheusbrief_], [um 66/67], [], [],
    [Tod des Paulus], [um 67], [], [\[Galba, Otho, Vitellius 68\]], 
    [_Judasbrief_], [um 70], [Zerstörung Jerusalems 70], [\[Vespasian 69–79\]],
    [], [], [], [\[Titus 79–81\]], 
    [_Johannesevangelium_], [um 95], [], [\[Domitian 81–96\]], 
    [_1\. - 3. Johannesbrief_], [um 95], [], [], 
    [_Offenbarung_], [um 95], [], [\[Nerva 96–98\]]
  )
]