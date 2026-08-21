#let callout(kind: "tip", title: none, body) = {
  let colors = (
    tip: rgb("#0c7927"),
    recommend: rgb("#0c7927"),
    note: rgb("#2058b7"),
    info: rgb("#2058b7"),
    warning: rgb("#9e6300"),
    experimental: rgb("#9e6300"),
    important: rgb("#7e5ac2"),
    caution: rgb("#cd3434"),
    secondary: rgb("#57606a"),
  )
  let accent = colors.at(kind, default: rgb("#2058b7"))

  block(
    fill: rgb("#f6f8fa"),
    stroke: (left: 3.5pt + accent, rest: none),
    inset: (x: 12pt, y: 10pt),
    radius: (right: 4pt),
    width: 100%,
    spacing: 1.2em,
    [
      #if title != none [
        #text(fill: accent, weight: "bold", size: 1.05em)[#title]
        #v(4pt)
      ]
      #body
    ]
  )
}

#let code_card(title: none, lang: none, highlight_lines: (), code_text) = {
  block(
    fill: rgb("#fcfcfc"),
    stroke: 0.5pt + rgb("#d0d7de"),
    radius: 4pt,
    width: 100%,
    clip: true,
    spacing: 1.2em,
    breakable: false,
    [
      #if title != none [
        #block(
          fill: rgb("#f6f8fa"),
          inset: (x: 12pt, y: 7pt),
          width: 100%,
          stroke: (bottom: 0.5pt + rgb("#d0d7de")),
          [
            #grid(
              columns: (1fr, auto),
              align: (left + horizon, right + horizon),
              text(size: 0.88em, weight: "bold", fill: rgb("#24292e"))[#title],
              if lang != none and lang != "" [
                #text(size: 0.78em, fill: rgb("#57606a"), font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"))[#lang]
              ]
            )
          ]
        )
      ]
      #block(
        inset: (top: 8pt, bottom: 8pt, x: 0pt),
        width: 100%,
        [
          #if title == none and lang != none and lang != "" [
            #place(top + right, dx: -12pt, dy: -2pt)[
              #text(size: 0.78em, fill: rgb("#57606a"), font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"))[#lang]
            ]
          ]
          #let code_lang = if lang != none and lang != "" { lang } else { "text" }
          #let lines = code_text.split("\n")
          #let l_idx = 1
          #for line in lines {
            let is_hl = highlight_lines.contains(l_idx)
            block(
              fill: if is_hl { rgb("#edf3fc") } else { none },
              stroke: (left: 3pt + if is_hl { rgb("#0175c2") } else { rgb(0, 0, 0, 0%) }, rest: none),
              inset: (left: 9pt, y: 2.5pt, right: 12pt),
              width: 100%,
              spacing: 0pt,
              text(font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"), size: 9.5pt)[
                #raw(lang: code_lang, block: false, if line == "" { " " } else { line })
              ]
            )
            l_idx += 1
          }
        ]
      )
    ]
  )
}

#let doc(
  title: none,
  paper: "a4",
  margin: (x: 1.8cm, y: 2cm),
  body
) = {
  set page(
    paper: paper,
    margin: margin,
    header: align(right)[
      #text(size: 8.5pt, fill: rgb("#57606a"))[#title]
    ],
    footer: [
      #align(center)[
        #text(size: 9pt, fill: rgb("#57606a"))[#context counter(page).display("1")]
      ]
    ]
  )

  set text(
    font: ("Helvetica Neue", "Helvetica", "Arial"),
    size: 10.5pt,
    fill: rgb("#24292e"),
    lang: "en",
  )

  show link: set text(fill: rgb("#0175c2"))

  set par(
    justify: true,
    leading: 0.65em,
  )

  show heading.where(level: 1): it => v(1.2em) + block(text(size: 1.8em, weight: "bold", fill: rgb("#0175c2"), it.body)) + v(0.6em)
  show heading.where(level: 2): it => v(1.1em) + block(text(size: 1.4em, weight: "bold", fill: rgb("#0175c2"), it.body)) + v(0.5em)
  show heading.where(level: 3): it => v(0.9em) + block(text(size: 1.2em, weight: "bold", fill: rgb("#24292e"), it.body)) + v(0.4em)

  show outline.entry.where(level: 1): it => {
    v(10pt, weak: true)
    strong(text(fill: rgb("#0175c2"), it))
  }

  show table: set text(size: 8.8pt, hyphenate: false)
  show table: set table(
    stroke: (x, y) => if y == 0 { (bottom: 1.5pt + rgb("#0175c2")) } else { (bottom: 0.5pt + rgb("#e1e4e8")) },
    fill: (x, y) => if y == 0 { rgb("#f6f8fa") } else if calc.even(y) { rgb("#fcfcfc") } else { none },
    inset: (x: 8pt, y: 7pt),
  )
  show table.cell.where(y: 0): set text(weight: "bold", fill: rgb("#1b1f23"))

  show raw.where(block: true): it => {
    block(
      fill: rgb("#fcfcfc"),
      stroke: 0.5pt + rgb("#d0d7de"),
      inset: (x: 12pt, y: 8pt),
      radius: 4pt,
      width: 100%,
      clip: true,
      spacing: 1.2em,
      [
        #if it.lang != none and it.lang != "" [
          #place(top + right, dx: 0pt, dy: -2pt)[
            #text(size: 0.78em, fill: rgb("#57606a"), font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"))[#it.lang]
          ]
        ]
        #text(font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"), size: 9.5pt, it)
      ]
    )
  }

  show raw.where(block: false): it => {
    if it.lang == none or it.lang == "" {
      box(
        fill: rgb("#f0f3f6"),
        inset: (x: 4pt, y: 0pt),
        outset: (y: 2.5pt),
        radius: 3pt,
        text(font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"), size: 9.2pt, it)
      )
    } else {
      text(font: ("Menlo", "SF NS Mono", "Monaco", "DejaVu Sans Mono", "Courier New"), size: 9.5pt, it)
    }
  }

  body
}

#show: doc.with(
  title: "$title$",
  paper: "$if(papersize)$$papersize$$else$a4$endif$",
)

$if(toc)$
#outline(indent: auto, depth: 5)
#pagebreak()
$endif$

$body$
