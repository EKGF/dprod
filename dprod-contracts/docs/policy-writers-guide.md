# DPROD Policy Writers Guide

A guide for data stewards writing data use policies with DPROD Contracts.

---

## 1. When to Use Policies vs Contracts

DPROD supports two document types for different purposes:

| Type | ODRL Base | Use Case | Parties |
|------|-----------|----------|---------|
| **Policy** (`odrl:Set`) | Set | Organizational rules, access controls | None (applies to anyone matching constraints) |
| **Offer / Contract** (`dprod:DataOffer`) | Offer | Bilateral agreements between teams | Provider (assigner) required |
| **DataContract** (`dprod:DataContract`) | Agreement | Accepts an offer and binds both parties | Both parties required |

Use **policies** (`odrl:Set`) when:
- Writing organizational data governance rules
- Defining access controls by role, purpose, or classification
- Setting restrictions that apply universally (no specific consumer)
- Encoding regulatory requirements (GDPR, data residency)

Use **contracts** when two specific teams need a bilateral agreement with SLAs. See [contracts-guide.md](contracts-guide.md) for contract authoring.

---

## 2. Quick Start

A minimal data use policy:

```turtle
@prefix odrl:     <http://www.w3.org/ns/odrl/2/> .
@prefix dprod:    <https://ekgf.org/dprod/spec/develop/> .
@prefix ex:       <https://example.org/> .
@prefix xsd:      <http://www.w3.org/2001/XMLSchema#> .

ex:policy a odrl:Set ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:target ex:customerData ;

    odrl:permission [
        a odrl:Permission ;
        odrl:assignee ex:analyticsTeam ;
        odrl:action odrl:read ;
        odrl:target ex:customerData ;
        odrl:constraint [
            a odrl:Constraint ;
            odrl:leftOperand ex:requestPurpose ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:analytics
        ]
    ] ;

    odrl:prohibition [
        a odrl:Prohibition ;
        odrl:action odrl:distribute ;
        odrl:target ex:customerData
    ] .
```

This policy says: the analytics team may read customer data for analytics purposes, and no one may distribute it.

---

## 3. Permission Patterns

### Purpose-Restricted Permission

Grant access only for a specific purpose.

```turtle
odrl:permission [
    a odrl:Permission ;
    odrl:assignee ex:complianceTeam ;
    odrl:action odrl:read ;
    odrl:target ex:transactionData ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:requestPurpose ;
        odrl:operator odrl:eq ;
        odrl:rightOperand ex:compliance
    ]
] .
```

### Classification-Based Permission

Grant access based on the data's classification level.

```turtle
odrl:permission [
    a odrl:Permission ;
    odrl:action odrl:read ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:classification ;
        odrl:operator odrl:isAnyOf ;
        odrl:rightOperand (ex:public ex:internal)
    ]
] .
```

### Role-Based Permission

Grant access based on the requesting agent's role.

```turtle
odrl:permission [
    a odrl:Permission ;
    odrl:action odrl:read ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:role ;
        odrl:operator odrl:eq ;
        odrl:rightOperand "data-analyst"
    ]
] .
```

### Time-Limited Permission

Grant access only before a certain date.

```turtle
odrl:permission [
    a odrl:Permission ;
    odrl:action odrl:read ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand odrl:dateTime ;
        odrl:operator odrl:lt ;
        odrl:rightOperand "2026-12-31T23:59:59Z"^^xsd:dateTime
    ]
] .
```

---

## 4. Prohibition Patterns

### No External Distribution

```turtle
odrl:prohibition [
    a odrl:Prohibition ;
    odrl:action odrl:distribute ;
    odrl:target ex:data
] .
```

### No PII Processing

Prohibit use of data classified as PII for certain processing modes.

```turtle
odrl:prohibition [
    a odrl:Prohibition ;
    odrl:action odrl:use ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:LogicalConstraint ;
        odrl:and (
            [
                a odrl:Constraint ;
                odrl:leftOperand ex:sensitivity ;
                odrl:operator odrl:eq ;
                odrl:rightOperand ex:pii
            ]
            [
                a odrl:Constraint ;
                odrl:leftOperand ex:processingMode ;
                odrl:operator odrl:eq ;
                odrl:rightOperand ex:modelTraining
            ]
        )
    ]
] .
```

### No Commingling

Prohibit mixing data with other sources.

```turtle
odrl:prohibition [
    a odrl:Prohibition ;
    odrl:action odrl:derive ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:derivationType ;
        odrl:operator odrl:eq ;
        odrl:rightOperand ex:commingled
    ]
] .
```

---

## 5. Constraint Patterns

Constraints restrict when rules apply. An `odrl:Constraint` has three parts:

| Part | Property | Description                                                                                   |
|------|----------|-----------------------------------------------------------------------------------------------|
| Left operand | `odrl:leftOperand` | What to check                                                                                 |
| Operator | `odrl:operator` | How to compare |
| Right operand | `odrl:rightOperand` | Expected value(s)                                                                             |

### Purpose Constraint

```turtle
odrl:constraint [
    a odrl:Constraint ;
    odrl:leftOperand ex:requestPurpose ;
    odrl:operator odrl:eq ;
    odrl:rightOperand ex:analytics
] .
```

### Classification Constraint

```turtle
odrl:constraint [
    a odrl:Constraint ;
    odrl:leftOperand ex:classification ;
    odrl:operator odrl:eq ;
    odrl:rightOperand ex:confidential
] .
```

### Jurisdiction Constraint

```turtle
odrl:constraint [
    a odrl:Constraint ;
    odrl:leftOperand ex:jurisdiction ;
    odrl:operator odrl:isAnyOf ;
    odrl:rightOperand ("US" "UK" "EU")
] .
```

### Retention Constraint

```turtle
odrl:constraint [
    a odrl:Constraint ;
    odrl:leftOperand ex:retentionAge ;
    odrl:operator odrl:gteq ;
    odrl:rightOperand "P7Y"^^xsd:duration
] .
```

### Environment Constraint

```turtle
odrl:constraint [
    a odrl:Constraint ;
    odrl:leftOperand ex:environment ;
    odrl:operator odrl:eq ;
    odrl:rightOperand ex:production
] .
```

---

## 6. Operands Quick Reference

All operands are `odrl:LeftOperand` values with exactly one
`dprod:operandSource` and one IRI-valued `dprod:operandProperty`, so a policy's
operands say which facts it needs. Which source an operand uses follows from
who knows the fact. Facts the platform already holds, about assets and parties,
are read from the state-of-the-world snapshot. The agent and the clock come from
the context. Only what the requester alone can say, such as the purpose, goes on
the request. The calling system assembles all three before it calls the
evaluator. Policies never traverse nested RDF.

### Request Operands

Facts only the requester can supply. `ex:recipientType` describes who will
receive the data, which need not be the requesting agent.

| Operand | Source | Property | Values / Type |
|---------|--------|----------|---------------|
| `ex:requestPurpose` | `dprod:requestSource` | `odrl:purpose` | `analytics`, `research`, `compliance`, `operations` |
| `ex:environment` | `dprod:requestSource` | `ex:environment` | `production`, `staging`, `development`, `sandbox` |
| `ex:processingMode` | `dprod:requestSource` | `ex:processingMode` | `human`, `automated`, `modelTraining`, `inference` |
| `ex:legalBasis` | `dprod:requestSource` | `ex:legalBasis` | `consent`, `contract`, `legalObligation`, `vitalInterest`, `publicTask`, `legitimateInterest` |
| `ex:derivationType` | `dprod:requestSource` | `ex:derivationType` | `commingled`, `nonSubstitutive`, `newProduct` |
| `ex:channel` | `dprod:requestSource` | `ex:channel` | String |
| `ex:serviceWindow` | `dprod:requestSource` | `ex:serviceWindow` | String |
| `ex:jurisdiction` | `dprod:requestSource` | `ex:jurisdiction` | String (country) |
| `ex:network` | `dprod:requestSource` | `ex:network` | `internalNetwork`, `externalNetwork`, `cloudNetwork` |
| `ex:consentId` | `dprod:requestSource` | `ex:consentId` | String |
| `ex:accessPattern` | `dprod:requestSource` | `ex:accessPattern` | `batch`, `streaming`, `interactive`, `api` |
| `ex:volumeLimit` | `dprod:requestSource` | `ex:volumeLimit` | Integer |
| `ex:rateLimit` | `dprod:requestSource` | `ex:rateLimit` | Integer |
| `ex:project` | `dprod:requestSource` | `ex:project` | String |
| `ex:recipientType` | `dprod:requestSource` | `ex:recipientType` | `internal`, etc. |

### State-of-the-World Operands

Facts the platform holds. The calling system copies those about the requested
asset and the requesting party onto the immutable world snapshot, along with
facts about the world such as market hours.

#### Asset facts

| Operand | Source | Property | Values / Type |
|---------|--------|----------|---------------|
| `ex:classification` | `dprod:stateSource` | `ex:classification` | `public`, `internal`, `confidential`, `restricted` |
| `ex:sensitivity` | `dprod:stateSource` | `ex:sensitivity` | `pii`, `mnpi`, `phi` |
| `ex:assetClass` | `dprod:stateSource` | `ex:assetClass` | String (equity, fx, etc.) |
| `ex:market` | `dprod:stateSource` | `ex:market` | String (NYSE, LSE, etc.) |
| `ex:isBenchmark` | `dprod:stateSource` | `ex:isBenchmark` | Boolean |
| `ex:residency` | `dprod:stateSource` | `ex:residency` | String (country) |
| `ex:retentionAge` | `dprod:stateSource` | `ex:retentionAge` | `xsd:duration` |
| `ex:expiry` | `dprod:stateSource` | `ex:expiry` | `xsd:dateTime` |
| `ex:timeliness` | `dprod:stateSource` | `ex:timeliness` | `realtime`, `nearRealtime`, `delayed`, `endOfDay`, `historical` |
| `ex:delayMinutes` | `dprod:stateSource` | `ex:delayMinutes` | Integer |
| `ex:auditRequired` | `dprod:stateSource` | `ex:auditRequired` | Boolean |
| `ex:completeness` | `dprod:stateSource` | `ex:completeness` | Decimal |
| `ex:volumeCount` | `dprod:stateSource` | `ex:volumeCount` | Integer |

#### Party facts

| Operand | Source | Property | Values / Type |
|---------|--------|----------|---------------|
| `ex:role` | `dprod:stateSource` | `ex:role` | String |
| `ex:organization` | `dprod:stateSource` | `ex:organization` | IRI |
| `ex:costCenter` | `dprod:stateSource` | `ex:costCenter` | String |

#### World facts

| Operand | Source | Property | Values / Type |
|---------|--------|----------|---------------|
| `ex:marketOpen` | `dprod:stateSource` | `ex:marketOpen` | Boolean |

Built-in scalar operands select `dprod:contextSource`: `dprod:currentAgent` uses
property `dprod:agent`, and standard `odrl:dateTime` uses `dprod:clock`.

---

## 7. Actions Quick Reference

### ODRL Common Vocabulary (used directly)

| Action | Definition | Hierarchy |
|--------|------------|-----------|
| `odrl:use` | General use | Top |
| `odrl:read` | Read/view | `includedIn use` |
| `odrl:display` | Display to users | `includedIn use` |
| `odrl:distribute` | Distribute to third parties | `includedIn use` |
| `odrl:delete` | Delete the asset | `includedIn use` |
| `odrl:modify` | Modify the asset | `includedIn use` |
| `odrl:aggregate` | Aggregate with other data | `includedIn use` |
| `odrl:anonymize` | Remove identifying info | `includedIn use` |
| `odrl:derive` | Create derived data | `includedIn use` |

### Custom Actions (example profile)

These actions are not DPROD terms. Each is minted in the `ex:` namespace and declared as an `odrl:Action` with `odrl:includedIn` its parent, in a profile the policy declares.

| Action | Definition | Parent (`odrl:includedIn`) |
|--------|------------|--------|
| `ex:nonDisplay` | Automated/programmatic use | `use` |
| `ex:conformTo` | Conform to schema/spec | `use` |
| `ex:log` | Log access | `inform` |
| `ex:notify` | Notify parties | `inform` |
| `ex:reportUsage` | Submit reports | `inform` |
| `ex:deliver` | Deliver data | `distribute` |
| `ex:query` | Query/select | `read` |
| `ex:export` | Export outside system | `distribute` |
| `ex:copy` | Copy to another location | `reproduce` |
| `ex:link` | Link/join datasets | `aggregate` |
| `ex:profile` | Create profiles | `derive` |
| `ex:calculateIndex` | Index calculation | `derive` |
| `ex:algorithmicTrading` | Automated trading | `nonDisplay` |

Action hierarchy uses `odrl:includedIn`. A permission on `odrl:use` implicitly permits all actions below it.

---

## 8. Combining Constraints

### Logical AND

All conditions must be true. Use `odrl:LogicalConstraint` with `odrl:and`:

```turtle
odrl:constraint [
    a odrl:LogicalConstraint ;
    odrl:and (
        [
            a odrl:Constraint ;
            odrl:leftOperand ex:requestPurpose ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:compliance
        ]
        [
            a odrl:Constraint ;
            odrl:leftOperand ex:legalBasis ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:legitimateInterest
        ]
    )
] .
```

### Logical OR

At least one condition must be true. Use `odrl:or`:

```turtle
odrl:constraint [
    a odrl:LogicalConstraint ;
    odrl:or (
        [
            a odrl:Constraint ;
            odrl:leftOperand ex:requestPurpose ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:compliance
        ]
        [
            a odrl:Constraint ;
            odrl:leftOperand ex:requestPurpose ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:operations
        ]
    )
] .
```

### Logical NOT

Use `dprod:not` with a one-item RDF list to negate a constraint.

```turtle
odrl:constraint [
    a odrl:LogicalConstraint ;
    dprod:not ( [
        a odrl:Constraint ;
        odrl:leftOperand ex:environment ;
        odrl:operator odrl:eq ;
        odrl:rightOperand ex:production
    ] )
] .
```

This means: the constraint is satisfied when the environment is **not** production.

A `LogicalConstraint` must have exactly one of `odrl:and`, `odrl:or`, or `dprod:not`.

---

## 9. Common Policy Patterns

### Internal Analytics Only

```turtle
ex:policy a odrl:Set ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:target ex:data ;

    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read ;
        odrl:target ex:data ;
        odrl:constraint [
            a odrl:LogicalConstraint ;
            odrl:and (
                [
                    a odrl:Constraint ;
                    odrl:leftOperand ex:requestPurpose ;
                    odrl:operator odrl:eq ;
                    odrl:rightOperand ex:analytics
                ]
                [
                    a odrl:Constraint ;
                    odrl:leftOperand ex:recipientType ;
                    odrl:operator odrl:eq ;
                    odrl:rightOperand ex:internal
                ]
            )
        ]
    ] ;

    odrl:prohibition [
        a odrl:Prohibition ;
        odrl:action odrl:distribute ;
        odrl:target ex:data
    ] .
```

### Jurisdiction-Restricted

```turtle
odrl:permission [
    a odrl:Permission ;
    odrl:action odrl:read ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:jurisdiction ;
        odrl:operator odrl:isAnyOf ;
        odrl:rightOperand ("US" "UK")
    ]
] .
```

### Retention-Limited

```turtle
odrl:obligation [
    a odrl:Duty ;
    odrl:action odrl:delete ;
    odrl:target ex:data ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:retentionAge ;
        odrl:operator odrl:gteq ;
        odrl:rightOperand "P7Y"^^xsd:duration
    ]
] .
```

### Audit-Required

```turtle
odrl:obligation [
    a odrl:Duty ;
    odrl:action ex:log ;
    odrl:target ex:accessLog ;
    odrl:constraint [
        a odrl:Constraint ;
        odrl:leftOperand ex:classification ;
        odrl:operator odrl:eq ;
        odrl:rightOperand ex:confidential
    ] ;
    dprod:deadline "PT1H"^^xsd:duration
] .
```

---

## 10. Policy Review Checklist

1. Every policy declares `odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/>`
2. Conflict strategy defaults to `odrl:conflict odrl:prohibit`, inherited from the profile. This default deviates from ODRL §2.10 and is kept for backward compatibility; do not rely on it. Avoid overlapping permissions and prohibitions, or declare `odrl:conflict` on the policy
3. A policy-level `odrl:target` is optional; when present it supplies the inherited target for rules that omit one
4. Each permission and prohibition has exactly one `odrl:action` and at most one rule-level `odrl:target`; a rule with neither its own nor an inherited target applies to any asset
5. Each duty has exactly one `odrl:action`
6. Each constraint has `leftOperand`, `operator`, and `rightOperand`
7. LogicalConstraints use exactly one of `odrl:and`, `odrl:or`, or `dprod:not`
8. Every operand has exactly one `dprod:operandSource` and one IRI-valued `dprod:operandProperty`; no `dprod:path` is used. The built-in `dprod:currentAgent` and `odrl:dateTime` are exempt: the profile vocabulary already binds them to the evaluation context. Bind your own minted operands rather than core ODRL ones, since a binding on a shared operand IRI applies in every graph it is merged into
9. Every custom action is declared as an `odrl:Action` with `odrl:includedIn` in a profile the policy declares
10. Prohibitions cover the intended restrictions (prohibition overrides permission)
11. Duties have appropriate deadlines where time-sensitive
12. Classification and sensitivity values match the DPROD vocabulary
13. Validate against SHACL shapes:

```bash
shacl validate --shapes dprod-contracts-shapes.ttl --data my-policy.ttl
```

---

## Further Reading

- [overview.md](overview.md) -- What is DPROD Contracts?
- [specification.md](specification.md) -- Technical vocabulary reference
- [term-mapping.md](term-mapping.md) -- Business term -> property mapping
- [examples/data-use-policy.ttl](../examples/data-use-policy.ttl) -- Complete working policy example
- [examples/baseline.ttl](../examples/baseline.ttl) -- Comprehensive test data

---

**Version**: 0.7 | **Date**: 2026-02-04
