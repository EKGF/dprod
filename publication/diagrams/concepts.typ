#import "style.typ": *

#let concept(pos, name, number, question, product: false) = item(pos,
  card(315, name, number, (label(question, size: 20),), row-height: 42,
    accent: if product { blue } else { teal },
    tint: if product { sky } else { mint }))

#figure("Four parts of a data product description",
  "Products connect to data services through ports and to datasets. Datasets have distributions accessed through services.", {
  concept((0, 0), "Data Product", "01", "What is it for?", product: true)
  concept((485, 0), "Data Service", "02", "How do I exchange it?")
  concept((0, -200), "Dataset", "03", "What does it mean?")
  concept((485, -200), "Distribution", "04", "In which form?")
  arrow((157.5, 0), (327.5, 0), "ports", color: blue)
  arrow((0, -53), (0, -147), "datasets", color: blue, side: center)
  arrow((485, -53), (485, -147), "access", color: blue, side: center)
  arrow((157.5, -200), (327.5, -200), "forms", color: teal)
})
