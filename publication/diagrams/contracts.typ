#import "style.typ": *

#let policy(title, parent, rows) = card(340, title,
  [#label("extends", size: 14, color: muted) #label(parent, size: 15, color: muted)], rows.map(((name, prop)) =>
  grid(columns: (1fr, auto), align: left + horizon,
    label(name, size: 15),
    label(prop, size: 15, color: if prop.starts-with("dprod:") { blue } else { muted }))),
  row-height: 240 / rows.len())

#let state(pos, name, color: ink, fill: paper) = node(
  pos, label(name, size: 18, color: color, bold: true),
  width: 142pt, height: 48pt, inset: 0pt, corner-radius: 24pt,
  stroke: 1.5pt + color, fill: fill)

#figure("Data offers, contracts and duty states",
  "A consumer accepts a provider’s offer. The contract identifies the accepted offer. Each duty becomes active when its condition is met, then is fulfilled when performed or violated when its deadline passes.", {
  item((0, 0), policy("DataOffer", "odrl:Offer", (
    ("Provider", "odrl:assigner"),
    ("Provider duties", "odrl:obligation"),
    ("Consumer rights", "odrl:permission"),
    ("Prohibitions", "odrl:prohibition"),
    ("Schedules", "dprod:schedule"),
    ("Offer status", "dprod:offerLifecycleStatus"),
  )))
  item((510, 0), policy("DataContract", "odrl:Agreement", (
    ("Provider", "odrl:assigner"),
    ("Consumer", "odrl:assignee"),
    ("Provider duties", "odrl:obligation"),
    ("Consumer rights", "odrl:permission"),
    ("Consumer duties", "odrl:obligation"),
    ("Prohibitions", "odrl:prohibition"),
    ("Contract status", "dprod:contractLifecycleStatus"),
    ("Duty state", "dprod:dutyState"),
  )))
  arrow((170, 20), (340, 20), "Accept offer")
  arrow((340, -20), (170, -20), "dprod:acceptsOffer", color: blue, side: bottom)

  cetz.draw.line((-170, -180), (680, -180), stroke: 1.25pt + rule)
  item((255, -215), label("Duty state", size: 21, bold: true))
  item((255, -244), label("The evaluator computes each duty’s state independently of the offer and contract statuses.", color: muted))

  state((-83, -343), "Pending")
  arrow((-12, -343), (165, -343), "Condition met")
  state((236, -343), "Active", color: blue, fill: sky)
  state((593, -302), "Fulfilled", color: teal, fill: mint)
  state((593, -384), "Violated", color: rgb("#963d21"), fill: rgb("#fff0e9"))
  for (y, caption) in ((-302, "Action performed"), (-384, "Deadline passed")) {
    edge((307, -343), (348, -343), (348, y), (522, y), "-|>",
      label(caption, size: 15, color: muted, bold: true), label-pos: 2.5,
      label-side: top, label-sep: 8pt, corner-radius: 8pt, stroke: 1.7pt + muted)
  }
})
