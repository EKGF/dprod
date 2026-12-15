[ODRL](https://www.w3.org/TR/odrl-model/) is a W3C standard to describe rights and entitlements.
Based on ODRL, data product and dataset publishers can describe policies in a consistent, standard and machine-readable manner. Policies contain permissions and prohibitions on specific actions that are required to be met by stakeholders.

In addition, policies may be limited by constraints (eg. temporal or geographical constraints) and duties (eg. payments) that may be imposed on the permissions.

Policies and their permitted or prohibited actions can be described at different levels, eg. a policy can target a data product, a dataset, a data service or even a column.

Sophisticated engines should interpret and enforce the ODRL policies at the appropriate level eg.:

```turtle
@prefix odrl: <http://www.w3.org/ns/odrl/2/> .
@prefix examplePolicy: <https://data.org/policy/> .
@prefix exampleProduct: <https://data.org/data-product/> .
@prefix exampleDataset: <https://data.org/dataset/> .

examplePolicy:A odrl:target exampleProduct:ProductA .
examplePolicy:B odrl:target exampleDataset:DatasetA1 .
```

An example of an agreement follows. It permits the members of the EMEA and APAC staff collection to use all the datasets of the equity trade product while they are working inside EMEA or APAC. It is written to the DPROD Data Contracts profile: collection membership is stated explicitly with `odrl:partOf`, and the region condition is an `odrl:Constraint` on the permission whose left operand, `ex:workRegion`, declares where its value comes from (the request):

```json
{
  "@context": [
    "https://ekgf.org/dprod/spec/develop/dprod-simple.jsonld",
    {
      "ex": "https://example.org/",
      "reg": "https://www.region.taxonomy/v/1/"
    }
  ],
  "@graph": [
    {
      "id": "https://data.org/policy/equityTradeRegionalUse",
      "type": "Agreement",
      "profile": "https://ekgf.org/dprod/spec/develop/contracts/profile/",
      "assigner": "ex:adamSmith",
      "assignee": "ex:emeaAndApacStaff",
      "target": "https://y.com/products/equity-trade-xxx",
      "permission": {
        "type": "Permission",
        "description": "EMEA and APAC staff may use all the datasets of the product while they are working inside EMEA or APAC.",
        "assignee": "ex:emeaAndApacStaff",
        "action": "use",
        "constraint": {
          "type": "Constraint",
          "leftOperand": {
            "id": "ex:workRegion",
            "operandSource": "requestSource",
            "operandProperty": "ex:workRegion"
          },
          "operator": "isAnyOf",
          "rightOperand": {
            "@list": [
              { "id": "reg:EMEA" },
              { "id": "reg:APAC" }
            ]
          }
        }
      }
    },
    { "id": "ex:adamSmith", "type": "Party" },
    { "id": "ex:emeaAndApacStaff", "type": "PartyCollection" },
    { "id": "ex:alice", "type": "Party", "partOf": "ex:emeaAndApacStaff" },
    { "id": "ex:bob", "type": "Party", "partOf": "ex:emeaAndApacStaff" }
  ]
}
```
