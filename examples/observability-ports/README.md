An Observability Port is a designated interface or endpoint in a system or 
application specifically used for monitoring and diagnostic purposes. 
It allows external tools or services to collect and analyze data related to 
the system's performance, health, and behaviour.
By exposing metrics, logs, and traces through this port, administrators and 
developers can gain insights into the system's state, troubleshoot issues, 
and ensure it operates efficiently and reliably.

## Defining Observability Ports in DPROD

DPROD has a schema-first design. 
The first thing to do is define a schema for the 
logging information. 
It could be a schema based on OpenTelemetry, but this 
uses RLOG (which is a semantic ontology for logging).

In this example that schema is `https://y.com/schema/ObservabilityLog`,
whose log entries are RLOG `rlog:Entry` instances.
To find the Observability Port, query the ports to identify the 
ones whose dataset conforms to that schema:

```text
outputPort >> isAccessServiceOf >> isDistributionOf >> conformsTo >> https://y.com/schema/ObservabilityLog
```

## Example Data Product with Observability Port

The example data product reads from one input port, an output port of an
upstream bond reference data product, and has two output ports of its own:
one with the data and one with the logging. 
This query will return the URI of the port that returns logging 
data: `https://y.com/products/uk-bonds/port/2024-observability`.

Here is an example of a data product with an observability port:

```json
{
  "@context": "https://ekgf.org/dprod/spec/develop/dprod-simple.jsonld",
  "@graph": [
    {
      "id": "https://y.com/products/uk-bonds",
      "type": "DataProduct",
      "inputPort": [
        {
          "id": "https://y.com/products/bond-reference-data/port/2024-data",
          "type": "DataService",
          "label": "Upstream bond reference data port"
        }
      ],
      "outputPort": [
        {
          "id": "https://y.com/products/uk-bonds/port/2024-observability",
          "type": "DataService",
          "label": "Observability Port",
          "endpointURL": "https://y.com/products/uk-bonds/port/2024-observability",
          "isAccessServiceOf": {
            "type": "Distribution",
            "format": "https://www.iana.org/assignments/media-types/application/json",
            "isDistributionOf": {
              "id": "https://y.com/products/uk-bonds/dataset/2024-observability",
              "type": "Dataset",
              "conformsTo": "https://y.com/schema/ObservabilityLog"
            }
          }
        },
        {
          "id": "https://y.com/products/uk-bonds/port/2024-data",
          "type": "DataService",
          "label": "Data Port",
          "endpointURL": "https://y.com/products/uk-bonds/port/2024-data",
          "isAccessServiceOf": {
            "type": "Distribution",
            "format": "https://www.iana.org/assignments/media-types/application/json",
            "isDistributionOf": {
              "id": "https://y.com/products/uk-bonds/dataset/2024-data",
              "type": "Dataset",
              "conformsTo": "https://y.com/schema/Data"
            }
          }
        }
      ]
    }
  ]
}
```

Given that the schema defines the class for an observation, it can be used to 
find all observability ports on data product like this:

```text
[https://y.com/products/uk-bonds/port/2024-observability] >> isAccessServiceOf >> isDistributionOf >> conformsTo >> https://y.com/schema/ObservabilityLog
```

In Linked Data a SPARQL query would do that:

```sparql
PREFIX dcat:  <http://www.w3.org/ns/dcat#>
PREFIX dct:   <http://purl.org/dc/terms/>
PREFIX dprod: <https://ekgf.org/dprod/spec/develop/>

SELECT ?port
WHERE
{
  ?port a dcat:DataService .
  ?port dprod:isAccessServiceOf/dprod:isDistributionOf/dct:conformsTo <https://y.com/schema/ObservabilityLog> .
}
```

This query will return the URI of the port that provides logging
data: `https://y.com/products/uk-bonds/port/2024-observability`.
