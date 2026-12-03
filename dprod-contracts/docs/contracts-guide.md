# DPROD Contracts Guide

A guide for data platform teams using DPROD for data contracts and subscriptions.

---

## Overview

DPROD models internal data sharing agreements as ODRL 2.2 policies. A **DataOffer** is an offer from a data provider. A **DataContract** is an agreement that accepts an offer and binds provider and consumer to the rules it states.

```
DataOffer (Offer)          DataContract (Agreement)
+--------------------------+  +--------------------------+
| Provider duties          |  | Provider duties          |
| Consumer rights          |  | Consumer rights          |
| Prohibitions             |  | Consumer duties          |
| Schedule rules           |  | Prohibitions             |
+--------------------------+  | Status + duty state      |
              accept          +--------------------------+
            -------->
```

---

## Key Concepts

### DataOffer (Offer)

A `dprod:DataOffer` is a subclass of `odrl:Offer`. It specifies:

- **Provider** (`odrl:assigner`): the data team providing data
- **Target** (`odrl:target`): the data asset(s) covered -- inherited by rules unless overridden
- **Provider duties** (`odrl:obligation` with `dprod:subjectOfDuty` = provider): SLAs like delivery, notification, schema conformance
- **Consumer permissions** (`odrl:permission`): what consumers can do with the data
- **Consumer duties** (`odrl:obligation` without subject in Offer): obligations consumers accept upon subscribing
- **Prohibitions** (`odrl:prohibition`): what consumers cannot do

### DataContract (Agreement)

A `dprod:DataContract` is a subclass of `odrl:Agreement`. It adds:

- **Consumer** (`odrl:assignee`): the subscribing team
- **Effective/expiration dates**: contract period
- **Lifecycle status**: authored administrative status of the contract
- **Duty state**: evaluator-computed state of each obligation

### Provider Duties

Provider duties use custom actions minted in the `ex:` namespace, each declared as an `odrl:Action` with `odrl:includedIn` its ODRL parent (`ex:deliver` in `odrl:distribute`, `ex:notify` in `odrl:inform`, `ex:conformTo` in `odrl:use`):

| Action | Description | Example |
|--------|-------------|---------|
| `ex:deliver` | Deliver data to consumers | Daily market data delivery |
| `ex:notify` | Send notifications | Schema change notification |
| `ex:conformTo` | Maintain conformance to a standard | Schema/quality SLA |

### Consumer Duties

| Action | Description | Example |
|--------|-------------|---------|
| `ex:reportUsage` | Submit usage reports (`odrl:includedIn odrl:inform`) | Monthly usage reporting |

### Permissions

Standard ODRL actions apply:

| Action | Description |
|--------|-------------|
| `odrl:display` | Display data |
| `ex:nonDisplay` | Non-display (algorithmic) use |
| `odrl:derive` | Create derived products |
| `odrl:read` | Read data |

---

## Step-by-Step Cookbook

Create your first DataOffer in five steps.

### Step 1: Declare the Contract

Every contract starts with a type, profile declaration, and provider identity.

```turtle
@prefix odrl:     <http://www.w3.org/ns/odrl/2/> .
@prefix dprod:    <https://ekgf.org/dprod/spec/develop/> .
@prefix dct:      <http://purl.org/dc/terms/> .
@prefix ex:       <https://example.org/> .
@prefix rdfs:     <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd:      <http://www.w3.org/2001/XMLSchema#> .

ex:dailyAt0600 a dprod:Schedule ;
    rdfs:label "Daily at 06:00 Europe/London" ;
    dct:conformsTo dprod:Rfc5545ScheduleFormat ;
    dprod:scheduleExpression "DTSTART;TZID=Europe/London:20260101T060000\nRRULE:FREQ=DAILY" .

ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:marketPrices ;
    dprod:offerLifecycleStatus dprod:Published .
```

### Step 2: Add Provider Duties (SLAs)

Provider duties declare what the data team commits to. The provider is identified by `dprod:subjectOfDuty` on each duty. Use `dprod:objectOfDuty` to identify who is affected (e.g., who receives notifications).

Rules inherit `odrl:target` from the policy unless they target a different asset.

```turtle
    # Daily delivery by 06:30 (target inherited from policy)
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:deliver ;
        dprod:schedule ex:dailyAt0600 ;
        dprod:deadline "PT30M"^^xsd:duration
    ] ;

    # Schema conformance (different target -- not inherited)
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:conformTo ;
        odrl:target ex:marketDataSchema
    ] ;
```

### Step 3: Add Consumer Permissions

Permissions define what subscribers can do. In an Offer, omit `odrl:assignee` -- it is filled when the subscription is created. Target is inherited from the policy.

```turtle
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:display
    ] ;

    odrl:permission [
        a odrl:Permission ;
        odrl:action ex:nonDisplay ;
        odrl:constraint [
            a odrl:Constraint ;
            odrl:leftOperand ex:recipientType ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:internal
        ]
    ] ;
```

### Step 4: Add Consumer Duties and Prohibitions

Consumer duties activate upon subscription. Prohibitions apply to all subscribers.

```turtle
    # Consumer must report usage monthly (different target -- not inherited)
    odrl:obligation [
        a odrl:Duty ;
        odrl:action ex:reportUsage ;
        odrl:target ex:usageStats ;
        dprod:deadline "P30D"^^xsd:duration
    ] ;

    # No external redistribution (target inherited from policy)
    odrl:prohibition [
        a odrl:Prohibition ;
        odrl:action odrl:distribute
    ] .
```

### Step 5: Create a DataContract

When a consumer accepts the offer, create a DataContract (Agreement) referencing the offer:

```turtle
ex:subscription a dprod:DataContract ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    dprod:acceptsOffer ex:contract ;
    odrl:assigner ex:dataTeam ;
    odrl:assignee ex:analyticsTeam ;
    dprod:effectiveDate "2026-02-01T00:00:00Z"^^xsd:dateTime ;
    dprod:expirationDate "2026-12-31T23:59:59Z"^^xsd:dateTime .
```

The contract materializes all duties from the offer with explicit `dprod:subjectOfDuty` on each.

---

## Provider Duty Patterns

### Timeliness Pattern (Delivery SLA)

Scheduled data delivery with a fulfillment window. Target inherited from policy.

```turtle
odrl:obligation [
    a odrl:Duty ;
    dprod:subjectOfDuty ex:dataTeam ;
    odrl:action ex:deliver ;
    dprod:schedule ex:dailyAt0600 ;
    dprod:deadline "PT30M"^^xsd:duration
] .
```


### Schema Pattern (Schema Conformance)

Provider guarantees data conforms to a published schema. Target differs from policy -- specify explicitly.

```turtle
odrl:obligation [
    a odrl:Duty ;
    dprod:subjectOfDuty ex:dataTeam ;
    odrl:action ex:conformTo ;
    odrl:target ex:marketDataSchema
] .
```

### Notification Pattern (Change Notification)

Provider must notify consumers of changes. Use `dprod:objectOfDuty` to identify who is notified. Express the agreed notice period as a refinement of the notify action: `ex:noticeGiven` `odrl:gteq` the period.[^notice]

```turtle
odrl:obligation [
    a odrl:Duty ;
    dprod:subjectOfDuty ex:dataTeam ;
    dprod:objectOfDuty ex:consumer ;
    odrl:action [
        rdf:value ex:notify ;
        odrl:refinement [
            a odrl:Constraint ;
            odrl:leftOperand ex:noticeGiven ;
            odrl:operator odrl:gteq ;
            odrl:rightOperand "P14D"^^xsd:duration
        ]
    ] ;
    odrl:target ex:schemaChanges
] .
```

### Quality SLA Pattern

Provider guarantees data quality via `conformTo`, refined by the level it must reach. The refinement narrows the action, so it states what the duty requires (ODRL 2.2 §2.6.3). A constraint on the duty would say when the duty applies instead.

```turtle
odrl:obligation [
    a odrl:Duty ;
    dprod:subjectOfDuty ex:dataTeam ;
    odrl:action [
        rdf:value ex:conformTo ;
        odrl:refinement [
            a odrl:Constraint ;
            odrl:leftOperand ex:timeliness ;
            odrl:operator odrl:eq ;
            odrl:rightOperand ex:realtime
        ]
    ] ;
    odrl:target ex:riskMetricsSchema
] .
```

The refinement can use any DPROD operand -- timeliness, completeness, volume, etc.

---

## Schedule

`dprod:schedule` links a duty or another DPROD resource to an identified,
reusable `dprod:Schedule`. The Schedule declares exactly one representation
through `dct:conformsTo` and exactly one `dprod:scheduleExpression`. The
referring resource defines what the occurrences mean. On a duty, the Schedule
and `dprod:deadline` define instance generation and the fulfillment window.

```turtle
ex:dailyAt0600 a dprod:Schedule ;
    rdfs:label "Daily at 06:00 Europe/London" ;
    dct:conformsTo dprod:Rfc5545ScheduleFormat ;
    dprod:scheduleExpression "DTSTART;TZID=Europe/London:20260101T060000\nRRULE:FREQ=DAILY" .

odrl:obligation [
    a odrl:Duty ;
    dprod:subjectOfDuty ex:dataTeam ;
    odrl:action ex:deliver ;
    dprod:schedule ex:dailyAt0600 ;
    dprod:deadline "PT30M"^^xsd:duration
] .
```

This means: deliver market prices daily at 06:00 (target inherited from policy), with a 30-minute window to fulfill.

The built-in formats are `dprod:Rfc5545ScheduleFormat` and
`dprod:PosixCrontabScheduleFormat`. POSIX crontab schedules also declare
`dprod:scheduleTimeZone`, because the five-field expression does not carry a
timezone. RFC 5545 expressions carry their timezone in `TZID`;
`dprod:scheduleTimeZone` is then redundant and, if present, must match the
embedded `TZID`. Extension formats must identify an exact dialect, declare
`dprod:carriesTimeZone` so validators know whether `dprod:scheduleTimeZone`
is required, and provide their own SHACL and processor profile. Unknown or
malformed formats fail validation or processing; they never silently produce
an empty schedule.

### Common RFC 5545 Schedule Expressions

An RFC 5545 `dprod:scheduleExpression` is iCalendar content: a `DTSTART` line
that anchors the first occurrence, the time of day, and the timezone (`TZID`),
followed by an `RRULE` line that defines the recurrence. Optional `EXDATE` /
`RDATE` lines remove or add specific occurrences. Time of day comes from
`DTSTART`, not from `BYHOUR`/`BYMINUTE` rule parts. The `\n` below is the
Turtle escape for the newline separating the lines, as in the example above.

| Pattern | `dprod:scheduleExpression` |
|---------|----------------------------|
| Daily at 06:00 | `DTSTART;TZID=Europe/London:20260101T060000\nRRULE:FREQ=DAILY` |
| Weekly on Monday at 09:00 | `DTSTART;TZID=Europe/London:20260105T090000\nRRULE:FREQ=WEEKLY;BYDAY=MO` |
| Monthly on the 1st | `DTSTART;TZID=Europe/London:20260101T000000\nRRULE:FREQ=MONTHLY;BYMONTHDAY=1` |
| Every 15 minutes | `DTSTART;TZID=Europe/London:20260101T000000\nRRULE:FREQ=MINUTELY;INTERVAL=15` |
| Hourly | `DTSTART;TZID=Europe/London:20260101T000000\nRRULE:FREQ=HOURLY` |
| Daily at 06:00, skipping Christmas Day | `DTSTART;TZID=Europe/London:20260101T060000\nRRULE:FREQ=DAILY\nEXDATE;TZID=Europe/London:20261225T060000` |

Each generated instance follows the standard duty lifecycle independently (Pending -> Active -> Fulfilled/Violated).

---

## Common Patterns Quick Reference

### Simple File Drop

Read-only access, no schedule, no consumer duties. Target inherited from policy.

```turtle
ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:referenceData ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read
    ] ;
    odrl:prohibition [
        a odrl:Prohibition ;
        odrl:action odrl:modify
    ] .
```

### API with SLA

Daily delivery, schema conformance, display + non-display, monthly reporting. Target inherited from policy unless overridden.

```turtle
ex:dailyAt0700 a dprod:Schedule ;
    rdfs:label "Daily at 07:00 Europe/London" ;
    dct:conformsTo dprod:Rfc5545ScheduleFormat ;
    dprod:scheduleExpression "DTSTART;TZID=Europe/London:20260101T070000\nRRULE:FREQ=DAILY" .

ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:customerData ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:deliver ;
        dprod:schedule ex:dailyAt0700 ;
        dprod:deadline "PT30M"^^xsd:duration
    ] ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:conformTo ;
        odrl:target ex:customerSchema
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:display
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action ex:nonDisplay
    ] ;
    odrl:obligation [
        a odrl:Duty ;
        odrl:action ex:reportUsage ;
        odrl:target ex:usageStats ;
        dprod:deadline "P30D"^^xsd:duration
    ] ;
    odrl:prohibition [
        a odrl:Prohibition ;
        odrl:action odrl:distribute
    ] .
```

### Mission-Critical Service

High-frequency delivery with quality SLA and change notification. Target inherited from policy unless overridden.

```turtle
ex:everyMinute a dprod:Schedule ;
    rdfs:label "Every minute Europe/London" ;
    dct:conformsTo dprod:PosixCrontabScheduleFormat ;
    dprod:scheduleTimeZone "Europe/London" ;
    dprod:scheduleExpression "* * * * *" .

ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:riskMetrics ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:deliver ;
        dprod:schedule ex:everyMinute ;
        dprod:deadline "PT30S"^^xsd:duration
    ] ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action [
            rdf:value ex:conformTo ;
            odrl:refinement [
                a odrl:Constraint ;
                odrl:leftOperand ex:timeliness ;
                odrl:operator odrl:eq ;
                odrl:rightOperand ex:realtime
            ]
        ] ;
        odrl:target ex:riskSchema
    ] ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action [
            rdf:value ex:notify ;
            odrl:refinement [
                a odrl:Constraint ;
                odrl:leftOperand ex:noticeGiven ;
                odrl:operator odrl:gteq ;
                odrl:rightOperand "P14D"^^xsd:duration
            ]
        ] ;
        odrl:target ex:schemaChanges
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:display
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action ex:nonDisplay
    ] .
```

### Multi-Dataset Contract

A single contract covering multiple targets. A rule without its own target applies to each of the policy's targets, so declare a target on each rule when rules differ by asset.

```turtle
ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:marketPrices , ex:referenceData , ex:riskMetrics ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read ;
        odrl:target ex:marketPrices
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read ;
        odrl:target ex:referenceData
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read ;
        odrl:target ex:riskMetrics
    ] .
```

---

## Advanced Topics

### Target Inheritance

`odrl:target` at the policy level is inherited by rules that don't declare their own target. This reduces redundancy:

```turtle
ex:contract a dprod:DataOffer ;
    odrl:target ex:marketPrices ;           # policy-level target
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read                # inherits ex:marketPrices
    ] ;
    odrl:obligation [
        a odrl:Duty ;
        dprod:subjectOfDuty ex:dataTeam ;
        odrl:action ex:conformTo ;
        odrl:target ex:marketDataSchema      # different target -- explicit
    ] .
```

**Rules**:
- Single-target policy: rules inherit the target unless they specify a different one
- Multi-target policy: a rule without its own target applies to each of the policy's targets, as one copy per target (ODRL compact-policy expansion)
- No policy-level target: a rule without its own target applies to any asset
- Named duties obtain their DPROD profile context from the containing policy that references them. They inherit that policy's target under the same rules as inline duties. A truly uncontained duty has no DPROD profile context and is not independently evaluable as a DPROD policy.

### Multi-Asset Contracts

A contract can cover multiple targets. A rule without its own target applies to each of them; a rule that applies to only some declares its own target:

```turtle
ex:contract odrl:target ex:asset1 , ex:asset2 ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:read ;
        odrl:target ex:asset1
    ] ;
    odrl:permission [
        a odrl:Permission ;
        odrl:action odrl:display ;
        odrl:target ex:asset2
    ] .
```

### Team Delegation

Use `odrl:partOf` with explicit `odrl:PartyCollection` nodes to model team hierarchies. A permission granted to a team applies to its members through DPROD's typed transitive collection matching:

```turtle
ex:analyst a odrl:Party ;
    odrl:partOf ex:analyticsTeam .

ex:analyticsTeam a odrl:PartyCollection ;
    odrl:partOf ex:tradingDivision .

ex:tradingDivision a odrl:PartyCollection .
```

### Version Chains

Use `prov:wasRevisionOf` to link contract versions:

```turtle
ex:contractV2 a dprod:DataOffer ;
    prov:wasRevisionOf ex:contractV1 .

ex:contractV3 a dprod:DataOffer ;
    prov:wasRevisionOf ex:contractV2 .
```

DataContracts reference the specific offer version they accept:

```turtle
ex:subscription dprod:acceptsOffer ex:contractV2 .
```

### Expiration

Contracts and subscriptions can have explicit expiration dates:

```turtle
ex:subscription a dprod:DataContract ;
    dprod:effectiveDate "2026-01-15T00:00:00Z"^^xsd:dateTime ;
    dprod:expirationDate "2026-12-31T23:59:59Z"^^xsd:dateTime .
```

---

## Lifecycle

An evaluator computes the state of each duty (`dprod:dutyState`) from observable facts:

```
         condition true
Pending ──────────────> Active
                         |  |
          action done    |  |  deadline passed
                         v  v
                   Fulfilled  Violated
```

- **Pending**: condition not yet met
- **Active**: condition met, action required
- **Fulfilled**: action performed
- **Violated**: deadline passed without the action

These four concepts form `dprod:DutyStateScheme`. Only duty state is computed and has transitions; it is evaluator output for a duty instance and is never written into a contract.

Offers and contracts have no computed state. Their status is authored with `dprod:offerLifecycleStatus` or `dprod:contractLifecycleStatus`, using any `skos:Concept`. DPROD's optional `dprod:DataContractLifecycleStatus` scheme offers `dprod:Draft`, `dprod:Published`, `dprod:Withdrawn` and `dprod:Superseded` for offers, and `dprod:Draft`, `dprod:InForce`, `dprod:Superseded` and `dprod:Expired` for contracts. The profile defines no transitions between them.

---

## Versioning

Contracts can be versioned using `prov:wasRevisionOf`. The fragment below shows only the version link; a complete offer also needs its profile, assigner and rules:

```turtle
ex:contractV2 a dprod:DataOffer ;
    # … odrl:profile, odrl:assigner and rules as in any DataOffer
    prov:wasRevisionOf ex:contractV1 .
```

DataContracts reference the offer they accept via `dprod:acceptsOffer`. The link records lineage only: like any `odrl:Agreement`, a contract inherits no rules from the offer, so it restates the rules it binds the parties to.

```turtle
ex:subscription dprod:acceptsOffer ex:contractV2 .
```

---

## Complete Example

See [examples/data-contract.ttl](../examples/data-contract.ttl) for a full working contract with bilateral duties, schedule, schema conformance, and subscription.

For comprehensive test data covering all patterns, see [examples/baseline.ttl](../examples/baseline.ttl).

---

## Validation Checklist

1. Every policy declares `odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/>`
2. Conflict strategy defaults to `odrl:conflict odrl:prohibit`, inherited from the profile; declare `odrl:conflict` on a policy only to override that default
3. DataOffer has `odrl:assigner` (provider)
4. DataContract has both `odrl:assigner` and `odrl:assignee`
5. DataContract has `dprod:acceptsOffer` referencing a DataOffer
6. Each duty has exactly one `odrl:action`
7. Each permission and prohibition has exactly one `odrl:action` and at most one `odrl:target`; a rule with no effective target applies to any asset
8. Provider duties have `dprod:subjectOfDuty` set to the provider
9. Deadlines use `xsd:dateTime` or `xsd:duration`
10. Schedule references use IRIs; each Schedule has one exact format and one expression
11. RFC 5545 schedules include `DTSTART` with `TZID`; schedules whose format carries no timezone (such as POSIX crontab) declare an IANA timezone; extension formats declare `dprod:carriesTimeZone`
12. Constraints have `leftOperand`, `operator`, and `rightOperand`
13. LogicalConstraints use exactly one of `odrl:and`, `odrl:or`, or `dprod:not`
14. Validate against SHACL shapes:

```bash
shacl validate --shapes dprod-contracts-shapes.ttl --data my-contract.ttl
```

[^notice]: A `dprod:deadline` runs forward from when a duty becomes active, not back from a later action, so it cannot express advance notice. The notice requirement is therefore a refinement of the notify action: `ex:noticeGiven` is an `odrl:LeftOperand` minted in the `ex:` namespace, bound with `dprod:operandSource dprod:stateSource` and `dprod:operandProperty ex:noticeGiven`, so the evaluator reads how far ahead the notification was given from the state snapshot and compares it with `odrl:gteq P14D`.
