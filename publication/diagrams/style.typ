#import "@preview/fletcher:0.6.0": cetz, node, edge

#let ink = rgb("#192f48")
#let muted = rgb("#445d74")
#let rule = rgb("#c4d3df")
#let blue = rgb("#244eaa")
#let teal = rgb("#086858")
#let sky = rgb("#eaf1ff")
#let mint = rgb("#e3f5f1")
#let paper = rgb("#f6f9fc")

#let figure(title, description, body) = {
  set page(width: auto, height: auto, margin: 12pt, fill: white)
  set text(font: "Arial", size: 16pt, fill: ink, lang: "en")
  metadata((title: title, description: description))
  cetz.canvas(length: 1pt, body)
}

// Typst normally outlines SVG glyphs. For publication, retain each label's
// baseline and style so the exporter can emit native SVG text instead.
#let label(s, size: 16, color: ink, bold: false) = box({
  set text(size: size * 1pt, fill: color, weight: if bold { "bold" } else { "regular" })
  if "native" in sys.inputs {
    context {
      let p = here().position()
      metadata((s: s, x: p.x.pt(), y: (p.y + measure(s).height).pt(),
        size: size, color: color.to-hex(), bold: bold))
    }
    hide(s)
  } else {
    s
  }
})

#let item = node.with(inset: 0pt, stroke: none, fill: none)
#let arrow(a, b, caption, color: muted, side: top) = {
  edge(a, b, "-|>", box(inset: (x: 4pt, y: 4pt), fill: white)[
    #label(caption, size: 15, color: color, bold: true)
  ], label-side: side, stroke: 1.7pt + color)
}

// Class headings share a visual vocabulary across all three views.
#let card(width, title, qualifier, rows, accent: blue, tint: sky, row-height: 26) = {
  let width = width * 1pt
  let heading = block(width: width, height: 50pt, inset: (x: 16pt),
    fill: tint, radius: (top: 9pt), stroke: (bottom: 1pt + rule),
    align(horizon, grid(columns: (1fr, auto), align: left + horizon,
      label(title, size: 21, color: accent, bold: true),
      if type(qualifier) == str { label(qualifier, size: 15, color: accent) } else { qualifier })))
  let fields = rows.enumerate().map(((i, row)) => block(
    width: width - 2pt, height: row-height * 1pt, inset: (x: 15pt),
    fill: if calc.odd(i) { paper },
    align(left + horizon, row)))
  block(radius: 9pt, fill: white, stroke: 1.6pt + rule,
    align(center, stack(dir: ttb, heading, 7pt, ..fields, 7pt)))
}
