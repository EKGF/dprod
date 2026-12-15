#import "style.typ": *

#let class(title, fields, height: 208, product: false) = card(
  310, title, if product { "dprod:DataProduct" } else { "dcat:" + title },
  row-height: height / fields.len(),
  fields.map(s => label(s)), accent: if product { blue } else { teal },
  tint: if product { sky } else { mint })

#figure("DPROD information model",
  "A data product has input and output datasets and ports (data services). Datasets have distributions, which provide access through data services.", {
  item((0, 0), class("Data Product", (
    "dataProductOwner", "dataProductLifecycleStatus", "description", "domain",
    "hasPolicy", "label", "purpose", "type",
  ), product: true))
  item((556, 0), class("Dataset", (
    "conformsTo", "description", "hasPolicy", "informationSensitivityClassification",
    "label", "type",
  )))
  item((0, -332), class("DataService", (
    "endpointDescription", "endpointURL", "protocol", "securitySchemaType",
  ), height: 104))
  item((556, -332), class("Distribution", (
    "conformsTo", "description", "format",
  ), height: 104))

  arrow((155, 28), (401, 28), "inputDataset", color: blue)
  arrow((155, -38), (401, -38), "outputDataset", color: blue)
  arrow((-68, -136), (-68, -248), "inputPort", color: blue, side: center)
  arrow((68, -136), (68, -248), "outputPort", color: blue, side: center)
  arrow((488, -136), (488, -248), "distribution", color: teal, side: center)
  arrow((624, -248), (624, -136), "isDistributionOf", color: blue, side: center)
  arrow((401, -314), (155, -314), "accessService", color: teal)
  arrow((155, -350), (401, -350), "isAccessServiceOf (inverse)", color: blue, side: bottom)
})
