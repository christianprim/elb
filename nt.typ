#import "elberfelder.typ": testament, margin-inside, margin-outside

#let start-page = int(sys.inputs.at("start_page", default: "1"))
#counter(page).update(start-page)

#set page(
  paper: "a5",
  margin: (top: 1.5cm, bottom: 2cm, inside: margin-inside, outside: margin-outside),
  header: none
)

#if calc.even(start-page) [
  #pagebreak()
]
#testament("Das Neue Testament", toc-title: "Die Bücher des Neuen Testaments")