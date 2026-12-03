# DPROD Contracts Technical Specification

The contracts profile identifier is [`https://ekgf.org/dprod/spec/develop/contracts/profile/`](https://ekgf.org/dprod/spec/develop/contracts/profile/).
Policies declare this IRI with `odrl:profile`. It identifies the contracts profile;
the DPROD ontology and term namespace remain `https://ekgf.org/dprod/spec/develop/`.

RDF/OWL vocabulary reference for the DPROD Contracts ODRL 2.2 profile.

---

## 1. Introduction

This document is a vocabulary reference for implementers. It defines every class and property that DPROD Contracts adds to ODRL 2.2, their types, domains, ranges, and cardinalities.

**Scope**: This document covers the RDF/OWL vocabulary. For formal evaluation semantics, see [formal-semantics.md](formal-semantics.md). For practical authoring guidance, see [contracts-guide.md](contracts-guide.md) and [policy-writers-guide.md](policy-writers-guide.md).

**Source files**:

| File | Contents |
|------|----------|
| `dprod-contracts.ttl` | Core ontology (classes, properties) |
| `dprod-contracts-shapes.ttl` | SHACL validation shapes |

---

## 2. Namespace Declarations

```turtle
@prefix odrl:        <http://www.w3.org/ns/odrl/2/> .
@prefix dprod:    <https://ekgf.org/dprod/spec/develop/> .
@prefix dprod-contracts-shapes: <https://ekgf.org/dprod/spec/develop/contracts/shapes/> .
@prefix rdf:         <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix rdfs:        <http://www.w3.org/2000/01/rdf-schema#> .
@prefix owl:         <http://www.w3.org/2002/07/owl#> .
@prefix xsd:         <http://www.w3.org/2001/XMLSchema#> .
@prefix skos:        <http://www.w3.org/2004/02/skos/core#> .
@prefix dct:         <http://purl.org/dc/terms/> .
@prefix prov:        <http://www.w3.org/ns/prov#> .
@prefix sh:          <http://www.w3.org/ns/shacl#> .
```

---

## 3. Class Definitions

### 3.1 Lifecycle Status and Duty State Concept Schemes

DPROD ships two `skos:ConceptScheme`s, one for authored statuses and one for computed duty states.

**`dprod:DataContractLifecycleStatus`** is an optional scheme of authored statuses. Policy authors may use it for `dprod:offerLifecycleStatus` and `dprod:contractLifecycleStatus`, extend it, or replace it with an enterprise taxonomy. The properties range over the open `skos:Concept` class; conformance never requires membership in the DPROD scheme. These statuses are set by the publisher or the contract management process. No evaluator computes them, and the profile defines no transitions between them.

| Individual | Label | Used for | Definition |
|------------|-------|----------|------------|
| `dprod:Draft` | draft | offers and contracts | Being prepared and not yet published or in force |
| `dprod:Published` | published | mainly offers | Made available by the provider and open to acceptance |
| `dprod:InForce` | in force | mainly contracts | Agreed and binding on its parties |
| `dprod:Withdrawn` | withdrawn | mainly offers | No longer open to acceptance; contracts that already accepted it are unaffected |
| `dprod:Superseded` | superseded | offers and contracts | Replaced by a newer version, typically linked with `prov:wasRevisionOf` |
| `dprod:Expired` | expired | mainly contracts | Past its expiration date and no longer binding |

**`dprod:DutyStateScheme`** holds the values of `dprod:dutyState`, which an evaluator computes:

| Individual | Label | Definition |
|------------|-------|------------|
| `dprod:Pending` | pending | The duty's activation condition is not yet satisfied |
| `dprod:Active` | active | The activation condition is satisfied and the action is required but not yet performed |
| `dprod:Fulfilled` | fulfilled | The action was performed within the duty's window; terminal |
| `dprod:Violated` | violated | The deadline passed without the action being performed; terminal |

**Duty-state transitions** (see [formal-semantics.md](formal-semantics.md) for the formal definition):

```
Pending -> Active    (condition becomes true)
Active  -> Fulfilled (action performed)
Active  -> Violated  (deadline passed without performance)
```

Only duty state has transitions. Offer and contract statuses are authored administrative facts; duty state is computed from observable facts. `dprod:dutyState` is not part of the lifecycle-status property hierarchy.

### 3.2 dprod:DataOffer

| Property | Value |
|----------|-------|
| **Type** | `owl:Class` |
| **Superclass** | `odrl:Offer` |
| **Label** | Data Offer |
| **Definition** | Policy offer defining data access terms |

**Required properties**:

| Property | Source | Cardinality |
|----------|--------|-------------|
| `odrl:profile` | ODRL | 1..* (must include DPROD Contracts profile URI) |
| `odrl:assigner` | ODRL | 1 |

**Recommended properties**:

| Property | Source | Cardinality |
|----------|--------|-------------|
| `odrl:target` | ODRL | 0..* |
| `dprod:offerLifecycleStatus` | DPROD | 0..1 |
| `dprod:effectiveDate` | DPROD | 0..1 |
| `dprod:expirationDate` | DPROD | 0..1 |

**Rule properties** (from ODRL):

| Property | Contains |
|----------|----------|
| `odrl:obligation` | Provider duties (with `dprod:subjectOfDuty`), consumer duties (without subject in Offer) |
| `odrl:permission` | Consumer permissions |
| `odrl:prohibition` | Restrictions |

**Example**:

```turtle
ex:contract a dprod:DataOffer ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    odrl:assigner ex:dataTeam ;
    odrl:target ex:marketPrices ;
    dprod:offerLifecycleStatus dprod:Published ;
    dprod:effectiveDate "2026-01-01T00:00:00Z"^^xsd:dateTime .
```

### 3.3 dprod:DataContract

| Property | Value |
|----------|-------|
| **Type** | `owl:Class` |
| **Superclass** | `odrl:Agreement` |
| **Label** | Data Contract |
| **Definition** | Agreement that accepts a data offer and binds provider and consumer to the rules it states |

**Required properties**:

| Property | Source | Cardinality |
|----------|--------|-------------|
| `odrl:profile` | ODRL | 1..* |
| `odrl:assigner` | ODRL | 1 |
| `odrl:assignee` | ODRL | 1 |
| `dprod:acceptsOffer` | DPROD | 1 |

**Recommended properties**:

| Property | Source | Cardinality |
|----------|--------|-------------|
| `dprod:contractLifecycleStatus` | DPROD | 0..1 |
| `dprod:effectiveDate` | DPROD | 0..1 |
| `dprod:expirationDate` | DPROD | 0..1 |

**Example**:

```turtle
ex:subscription a dprod:DataContract ;
    odrl:profile <https://ekgf.org/dprod/spec/develop/contracts/profile/> ;
    dprod:acceptsOffer ex:contract ;
    odrl:assigner ex:dataTeam ;
    odrl:assignee ex:analyticsTeam ;
    dprod:contractLifecycleStatus dprod:InForce ;
    dprod:effectiveDate "2026-01-15T00:00:00Z"^^xsd:dateTime ;
    dprod:expirationDate "2026-12-31T23:59:59Z"^^xsd:dateTime .
```

### 3.4 dprod:EvaluationContext

| Property | Value |
|----------|-------|
| **Type** | `owl:Class` |
| **Superclass** | `prov:Entity` |
| **Label** | Evaluation Context |
| **Definition** | Immutable, provenance-bearing input graph for one policy evaluation |

DPROD does not evaluate policies. An evaluator is an external program that
implements this specification. It is invoked by a calling system (for example an
application, an API gateway or a data platform) that needs an access decision.

The calling system constructs one context per evaluation and passes it, with the
policies, to the evaluator. Building the context is where facts are gathered:
the calling system describes what is being asked for, flattens every
policy-relevant fact onto the request or state node, and freezes the result. The
evaluator reads only the context it is given and MUST NOT query live data while
resolving operands (see formal-semantics.md §4.2).

The context is a `prov:Entity` and retains the exact request and state snapshot
provenance required to reproduce a decision. It has four normative roots:

| Property | Range | Definition |
|----------|-------|------------|
| `dprod:request` | `rdfs:Resource` | Authorization request graph |
| `dprod:state` | `prov:Entity` | Immutable state-of-the-world snapshot |
| `dprod:agent` | `odrl:Party` | Requesting agent |
| `dprod:clock` | `xsd:dateTime` | Evaluation timestamp |

Operand bindings select one of three closed sources:

| Source | Node selected |
|--------|---------------|
| `dprod:requestSource` | The request node: what is being asked for (agent, action, asset) plus any request facts the policies need, built by the calling system. It is plain RDF, not an `odrl:Request`. |
| `dprod:stateSource` | The state snapshot node: facts about the world at the time of the request, frozen by the calling system |
| `dprod:contextSource` | The evaluation context itself, which carries the built-in agent and clock |

`dprod:currentAgent` binds `contextSource` to property `dprod:agent`. Standard
`odrl:dateTime` binds `contextSource` to `dprod:clock`; DPROD does not define a
duplicate clock operand.

### 3.5 dprod:Schedule

| Property | Value |
|----------|-------|
| **Type** | `owl:Class` |
| **Label** | Schedule |
| **Definition** | Reusable, identified definition of scheduled occurrences |

A Schedule determines **when**, without determining **what** happens. Any DPROD
or ODRL resource may refer to it through `dprod:schedule`; that resource retains
the business meaning of the occurrences. Every Schedule has an IRI, exactly one
`dct:conformsTo` format, and exactly one `dprod:scheduleExpression`.

### 3.6 dprod:ScheduleFormat

| Property | Value |
|----------|-------|
| **Type** | `owl:Class` |
| **Label** | Schedule Format |
| **Definition** | Identified grammar and interpretation rules for schedule expressions |

Built-in individuals are `dprod:Rfc5545ScheduleFormat` and
`dprod:PosixCrontabScheduleFormat`. Every ScheduleFormat declares
`dprod:carriesTimeZone`: whether its expressions embed their own timezone
(true for RFC 5545, false for POSIX crontab). Extensions may define additional
identified formats, but must declare `dprod:carriesTimeZone`. An extension
format must also provide matching validation rules and a processor; this is a
conformance requirement on the extension's publisher that SHACL validation of a
policy cannot check. A general label such as “cron” is not an exact format.

---

## 4. Property Definitions

### 4.1 Lifecycle Status and Duty State

| Property | Super-property | Domain | Range | Cardinality | Definition |
|----------|----------------|--------|-------|-------------|------------|
| `dprod:lifecycleStatus` | — | — | `skos:Concept` | — | Core abstract super-property for authored lifecycle statuses |
| `dprod:dataProductLifecycleStatus` | `dprod:lifecycleStatus` | `dprod:DataProduct` | `skos:Concept` | 0..1 | Authored development lifecycle status of a data product |
| `dprod:offerLifecycleStatus` | `dprod:lifecycleStatus` | `dprod:DataOffer` | `skos:Concept` | 0..1 | Authored publication lifecycle status of a data offer |
| `dprod:contractLifecycleStatus` | `dprod:lifecycleStatus` | `dprod:DataContract` | `skos:Concept` | 0..1 | Authored administrative lifecycle status of a data contract |
| `dprod:dutyState` | — | `odrl:Duty` | `skos:Concept` | 0..1 | Evaluator-computed state of a duty instance, from `dprod:DutyStateScheme`; never authored; see §5 of formal-semantics.md |

The generic property and `dprod:dataProductLifecycleStatus` are defined by the core ontology. The contracts module defines only its domain-specific sub-properties. `dprod:dutyState` is deliberately outside the hierarchy because it is computed rather than authored.

All five properties are `owl:ObjectProperty`. Their values come from open SKOS taxonomies: `dprod:DataProductLifecycleStatus` and `dprod:DataContractLifecycleStatus` are optional starting points for the authored statuses, `dprod:DutyStateScheme` holds the computed duty states, and profiles MAY introduce additional `skos:Concept` values. The former mixed-capitalization spellings of the offer and contract properties are obsolete and fail SHACL validation.

### 4.2 dprod:deadline

| Property | Value |
|----------|-------|
| **Type** | `owl:DatatypeProperty` |
| **Domain** | `odrl:Duty` |
| **Range** | `xsd:dateTime` | `xsd:duration` (enforced by SHACL) |
| **Cardinality** | 0..1 per duty |
| **Definition** | Time constraint for duty fulfillment |

Two forms:

| Form | Datatype | Meaning | Example |
|------|----------|---------|---------|
| Absolute | `xsd:dateTime` | Fixed deadline | `"2026-12-31T23:59:59Z"^^xsd:dateTime` |
| Relative | `xsd:duration` | Offset from activation, or from each occurrence on a scheduled duty | `"P30D"^^xsd:duration` |

A deadline is a fulfilment window, not an ODRL constraint; to limit when a rule applies, use `odrl:dateTime` (§8.5).

### 4.3 Scheduling

| Property | Value |
|----------|-------|
| **Property** | `dprod:schedule` |
| **Type** | `owl:ObjectProperty` |
| **Domain** | None; reusable across DPROD and ODRL resources |
| **Range** | `dprod:Schedule` |
| **Duty cardinality** | 0..1 |
| **Definition** | Link to an identified reusable Schedule |

| Schedule property | Type | Cardinality | Definition |
|-------------------|------|-------------|------------|
| `dct:conformsTo` | IRI of `dprod:ScheduleFormat` | 1 | Exact grammar/dialect |
| `dprod:scheduleExpression` | `xsd:string` | 1 | Authoritative expression |
| `dprod:scheduleTimeZone` | IANA timezone string | 0..1 | Required when the format carries no timezone (`dprod:carriesTimeZone false`); when the format embeds a timezone, must match the embedded value if present |

```turtle
ex:dailyDelivery a dprod:Schedule ;
    rdfs:label "Daily delivery at 06:00 London time" ;
    dct:conformsTo dprod:Rfc5545ScheduleFormat ;
    dprod:scheduleExpression "DTSTART;TZID=Europe/London:20260101T060000\nRRULE:FREQ=DAILY" .

ex:deliveryDuty a odrl:Duty ;
    odrl:action ex:deliver ;
    dprod:schedule ex:dailyDelivery .
```

An RFC 5545 schedule must contain anchored `DTSTART` (with `TZID`) and `RRULE`
content, optionally followed by `EXDATE`/`RDATE` lines; the embedded `TZID` is
the timezone authority. A POSIX crontab schedule contains exactly five time
fields, separated by spaces or tabs, and
declares `dprod:scheduleTimeZone`. Unknown formats, malformed expressions, and
missing context are errors, not empty schedules. Bare frequency vocabulary
entries such as `dct:accrualPeriodicity` remain descriptive catalog metadata and
are not executable schedules.

On a duty, the schedule's occurrences from the duty's activation up to the
evaluation time are the duty's instances (formal semantics §5.5). The schedule
sets the times (for RFC 5545, from `DTSTART` and `TZID`); activation only
limits the range. Each instance follows the standard duty lifecycle
independently (Pending -> Active -> Fulfilled/Violated). The `deadline`
property defines the per-instance fulfillment window, and only an action at or
after the instance's occurrence fulfills it.

### 4.4 dprod:acceptsOffer

| Property | Value |
|----------|-------|
| **Type** | `owl:ObjectProperty` |
| **Domain** | `dprod:DataContract` |
| **Range** | `dprod:DataOffer` |
| **Cardinality** | 1 |
| **Definition** | The offer this contract accepts. The link records lineage; the contract inherits no rules from the offer. |

Like any `odrl:Agreement`, a contract is complete in itself. It restates the
offer's rules it takes over, and may narrow them or add to them.

### 4.5 dprod:effectiveDate

| Property | Value |
|----------|-------|
| **Type** | `owl:DatatypeProperty` |
| **Domain** | `dprod:DataOffer` | `dprod:DataContract` |
| **Range** | `xsd:dateTime` |
| **Cardinality** | 0..1 |
| **Definition** | When the contract/subscription becomes effective. Before this instant the policy is not applicable (formal semantics §7.3). |

### 4.6 dprod:expirationDate

| Property | Value |
|----------|-------|
| **Type** | `owl:DatatypeProperty` |
| **Domain** | `dprod:DataOffer` | `dprod:DataContract` |
| **Range** | `xsd:dateTime` |
| **Cardinality** | 0..1 |
| **Definition** | When the contract/subscription expires. After this instant the policy is not applicable (formal semantics §7.3); the instant itself is included. |

### 4.7 odrl:partOf Collection Membership

DPROD reuses `odrl:partOf` instead of defining parallel asset and party hierarchy properties. The relation is type-constrained by SHACL:

| Subject | Object |
|---------|--------|
| `odrl:Asset` | `odrl:AssetCollection` |
| `odrl:AssetCollection` | `odrl:AssetCollection` |
| `odrl:Party` | `odrl:PartyCollection` |
| `odrl:PartyCollection` | `odrl:PartyCollection` |

DPROD evaluators MUST apply the transitive closure of valid, same-kind `odrl:partOf` paths. This is profile evaluation semantics, not a redeclaration of the ODRL property as `owl:TransitiveProperty`. Cross-kind paths fail validation. Collections are explicit: `odrl:source` resolution and collection `odrl:refinement` are unsupported and fail validation.

The removed `dprod:partOf` and `dprod:memberOf` properties are breaking changes. Their use fails validation so obsolete contracts cannot silently acquire different semantics.

### 4.8 Operand Bindings

| Property | Type | Domain | Range | Cardinality | Definition |
|----------|------|--------|-------|-------------|------------|
| `dprod:operandSource` | `owl:ObjectProperty` | `odrl:LeftOperand` | `dprod:OperandSource` | exactly 1 | Selects request, state, or context source |
| `dprod:operandProperty` | `rdf:Property` | `odrl:LeftOperand` | IRI | exactly 1 | Direct property read from the selected source node |

The evaluator performs one lookup:

| Operand | Source | Property | Lookup |
|---------|--------|----------|--------|
| `ex:environment` | `requestSource` | `ex:environment` | `?request ex:environment ?value` |
| `ex:timeliness` | `requestSource` | `ex:timeliness` | `?request ex:timeliness ?value` |
| `ex:marketOpen` | `stateSource` | `ex:marketOpen` | `?state ex:marketOpen ?value` |
| `odrl:dateTime` | `contextSource` | `dprod:clock` | `?context dprod:clock ?value` |

The calling system MUST flatten policy-relevant facts onto the request and state
nodes before evaluation. A fact that sits more than one hop away in the source
data, such as the jurisdiction of the requesting agent's organisation, is
resolved by the calling system and written onto the request as one property. RDF lists, traversal through `odrl:target` or party
nodes, and extension sources are rejected. Missing bindings, missing or multiple
values, and type mismatches are evaluation errors, never `false`; evaluation
fails unless its outcome is decided without them (formal semantics §7.2).

### 4.9 dprod:not

| Property | Value |
|----------|-------|
| **Type** | `owl:ObjectProperty` |
| **Domain** | `odrl:LogicalConstraint` |
| **Range** | `rdf:List` containing exactly one `odrl:Constraint` or `odrl:LogicalConstraint` |
| **Cardinality** | 0..1 (exactly one of `odrl:and`, `odrl:or`, `dprod:not` per LogicalConstraint) |
| **SubPropertyOf** | `odrl:operand` |
| **Definition** | Logical negation on a constraint |

ODRL defines `odrl:and`, `odrl:or`, `odrl:xone` and `odrl:andSequence` but lacks negation. DPROD Contracts adds `dprod:not` as a unary logical operand, which ODRL 2.2 §3.3 allows a profile to do. A core ODRL processor that does not know this profile will not understand it (§8.9).

### 4.10 dprod:subjectOfDuty

| Property | Value |
|----------|-------|
| **Type** | `owl:ObjectProperty` |
| **SubPropertyOf** | `odrl:function` |
| **Domain** | `odrl:Duty` |
| **Range** | `odrl:Party` |
| **Cardinality** | 0..1 |
| **Definition** | Party bearing the duty (must perform the action) |

The duty bearer. Replaces `odrl:assignee` on duties to avoid role overloading -- in a bilateral agreement, the data provider is `odrl:assigner` at the policy level but would also need to be `odrl:assignee` on their own delivery duty. `dprod:subjectOfDuty` removes this confusion. Bridges to ODRL via `rdfs:subPropertyOf odrl:function` (the abstract umbrella for party-roles in a Rule), so ODRL processors retain a generic role link without inheriting the contested `odrl:assignee` semantics. Aligns with `md:subject` (W3C Market Data), which likewise scopes the property to `odrl:Duty`.

When `dprod:subjectOfDuty` is omitted, the bearer is the policy's `odrl:assignee`, or the requesting agent in a policy without one (formal semantics §3.2). Provider duties therefore name the provider explicitly.

### 4.11 dprod:objectOfDuty

| Property | Value |
|----------|-------|
| **Type** | `owl:ObjectProperty` |
| **SubPropertyOf** | `odrl:function` |
| **Domain** | `odrl:Duty` |
| **Range** | `odrl:Party` |
| **Cardinality** | 0..1 |
| **Definition** | Party affected by the duty action |

The party affected by or receiving the result of the duty action (e.g., who is notified, who receives the report). Bridges to ODRL via `rdfs:subPropertyOf odrl:function`. Aligns with `md:object` (W3C Market Data).

**ODRL Common Vocabulary alternatives**: ODRL defines action-specific party functions that may be more semantically precise than `dprod:objectOfDuty` in certain cases:

| ODRL Function | Use when... | Example |
|---|---|---|
| `odrl:informedParty` | The duty is to inform/notify a party | Schema change notification |
| `odrl:compensatedParty` | The duty involves compensation | License fee payment |
| `odrl:trackedParty` | The duty involves tracking/monitoring | Usage tracking |
| `odrl:consentingParty` | The duty requires obtaining consent | Data processing consent |

Use `dprod:objectOfDuty` as the generic alternative when no specific ODRL function fits, or when you prefer consistency across duty types. All are sub-properties of `odrl:function`.

---

## 5. SHACL Constraints Summary

Shapes are defined in `dprod-contracts-shapes.ttl`. Key constraints:

### Policy-level shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:PolicyShape` | `odrl:Policy` | Must declare `odrl:profile` (for engines with RDFS inference) |
| `dprod-contracts-shapes:SetShape` | `odrl:Set` | Must declare `odrl:profile`; may declare `odrl:target`; at least one clause |
| `dprod-contracts-shapes:OfferShape` | `odrl:Offer` | Must declare `odrl:profile`; exactly one `odrl:assigner`; at least one clause |
| `dprod-contracts-shapes:AgreementShape` | `odrl:Agreement` | Must declare `odrl:profile`; exactly one `odrl:assigner` and one `odrl:assignee`; at least one clause |

### Rule-level shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:PermissionShape` | `odrl:Permission` | Exactly one `odrl:action`, without `odrl:refinement`; at most one `odrl:target` (inherited from policy if absent) |
| `dprod-contracts-shapes:ProhibitionShape` | `odrl:Prohibition` | Exactly one `odrl:action`, without `odrl:refinement`; at most one `odrl:target` (inherited from policy if absent) |
| `dprod-contracts-shapes:DutyShape` | `odrl:Duty` | Exactly one `odrl:action`; `dprod:subjectOfDuty` 0..1; `dprod:objectOfDuty` 0..1; `dprod:deadline` 0..1 (dateTime/duration); `dprod:schedule` 0..1 (identified `dprod:Schedule`); `dprod:dutyState` 0..1 |
| `dprod-contracts-shapes:ActionShape` | Objects of `odrl:action` | An IRI, or a refined action: exactly one `rdf:value` IRI naming the action, and refinements that are `odrl:Constraint` or `odrl:LogicalConstraint` |

### Schedule shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:ScheduleReferenceShape` | Subjects using `dprod:schedule` | Values are IRIs identifying `dprod:Schedule` resources |
| `dprod-contracts-shapes:ScheduleShape` | `dprod:Schedule` | IRI identifier; one exact format; one string expression; built-in format requirements |

### Constraint-level shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:ConstraintShape` | `odrl:Constraint` | Exactly one `leftOperand`, `operator`, and at least one `rightOperand` |
| `dprod-contracts-shapes:LogicalConstraintShape` | `odrl:LogicalConstraint` | Exactly one of: `odrl:and`, `odrl:or`, or `dprod:not` |

### Contract-level shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:DataOfferShape` | `dprod:DataOffer` | Must declare `odrl:profile`; exactly one `odrl:assigner`; at least one clause; `dprod:offerLifecycleStatus` 0..1; effective/expiration dates 0..1 |
| `dprod-contracts-shapes:DataContractShape` | `dprod:DataContract` | Must declare `odrl:profile`; exactly one `odrl:assigner` and one `odrl:assignee`; exactly one `dprod:acceptsOffer` (must be `dprod:DataOffer`); at least one clause; `dprod:contractLifecycleStatus` 0..1; effective/expiration dates 0..1 |

### Operand shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:LeftOperandShape` | `odrl:LeftOperand` and objects of `odrl:leftOperand` | Exactly one closed `dprod:operandSource` and one IRI-valued `dprod:operandProperty`; `dprod:currentAgent` and `odrl:dateTime` are exempt because the profile vocabulary binds them to the evaluation context |
| `dprod-contracts-shapes:EvaluationContextShape` | `dprod:EvaluationContext` | Exactly one request, immutable state snapshot, requesting agent, and clock |

### Collection shapes

| Shape | Target | Key Constraints |
|-------|--------|-----------------|
| `dprod-contracts-shapes:PartOfShape` | Subjects of `odrl:partOf` | Asset membership must end in an `odrl:AssetCollection`; party membership must end in an `odrl:PartyCollection`; collection nesting must remain within the same kind |
| `dprod-contracts-shapes:AssetCollectionShape` | `odrl:AssetCollection` | Explicit membership only; rejects `odrl:source` and `odrl:refinement` |
| `dprod-contracts-shapes:PartyCollectionShape` | `odrl:PartyCollection` | Explicit membership only; rejects `odrl:source` and `odrl:refinement` |

### Rejection shapes

| Shape | Rejects | Message |
|-------|---------|---------|
| `dprod-contracts-shapes:RejectXoneShape` | `odrl:xone` | Not supported in DPROD Contracts |
| `dprod-contracts-shapes:RejectRemedyShape` | `odrl:remedy` | Noted as future extension |
| `dprod-contracts-shapes:RejectConsequenceShape` | `odrl:consequence` | Noted as future extension |
| `dprod-contracts-shapes:RejectTicketShape` | `odrl:Ticket` | Not supported |
| `dprod-contracts-shapes:RejectRequestShape` | `odrl:Request` | DPROD contracts reject odrl:Request because Offer-Request-Agreement semantics are undefined; support is deferred. |
| `dprod-contracts-shapes:RejectRuntimeReferenceShape` | `dprod:RuntimeReference` | Declare a normal `odrl:LeftOperand` with one source/property binding |
| `dprod-contracts-shapes:RejectOperandPathShape` | `dprod:path` | Normalize the input and use `dprod:operandSource` plus `dprod:operandProperty` |
| `dprod-contracts-shapes:RejectObsoleteDprodPartOfShape` | `dprod:partOf` | Use `odrl:partOf` |
| `dprod-contracts-shapes:RejectObsoleteDprodMemberOfShape` | `dprod:memberOf` | Use `odrl:partOf` |
| `dprod-contracts-shapes:RejectInheritAllowedShape` | `odrl:inheritAllowed` | Not supported |
| `dprod-contracts-shapes:RejectInheritFromShape` | `odrl:inheritFrom` | Not supported |
| `dprod-contracts-shapes:RejectMixedLifecycleStatusOnDataOfferShape` | Non-offer lifecycle properties on `dprod:DataOffer` | Use `dprod:offerLifecycleStatus` |
| `dprod-contracts-shapes:RejectMixedLifecycleStatusOnDataContractShape` | Non-contract lifecycle properties on `dprod:DataContract` | Use `dprod:contractLifecycleStatus` |
| `dprod-contracts-shapes:RejectMixedLifecycleStatusOnDataProductShape` | Contract lifecycle properties on `dprod:DataProduct` | Use `dprod:dataProductLifecycleStatus` |
| `dprod-contracts-shapes:RejectObsoleteOfferLifecycleStatusSpellingShape` | Legacy mixed-capitalization offer status property | Use the canonical offer lifecycle property |
| `dprod-contracts-shapes:RejectObsoleteContractLifecycleStatusSpellingShape` | Legacy mixed-capitalization contract status property | Use the canonical contract lifecycle property |
| `dprod-contracts-shapes:RejectObsoleteRecurrenceShape` | Legacy `dprod:recurrence` property | Use `dprod:schedule` and an identified Schedule |
| `dprod-contracts-shapes:RejectAnonymousScheduleShape` | A `dprod:Schedule` that is a blank node | A Schedule must have an IRI identifier |

---

## 6. Property Usage Matrix

Which concrete authoring properties are valid on which policy classes
(`dprod:lifecycleStatus` is abstract; runtime-only EvaluationContext roots are
documented in §3.4 and omitted):

| Property | Duty | Schedule | DataProduct | DataOffer | DataContract | LeftOperand | LogicalConstraint | Asset | Party |
|----------|------|----------|-------------|-----------|--------------|-------------|-------------------|-------|-------|
| `dprod:dutyState` | Yes | | | | | | | | |
| `dprod:dataProductLifecycleStatus` | | | Yes | | | | | | |
| `dprod:offerLifecycleStatus` | | | | Yes | | | | | |
| `dprod:contractLifecycleStatus` | | | | | Yes | | | | |
| `dprod:deadline` | Yes | | | | | | | | |
| `dprod:schedule` | Yes* | | | | | | | | |
| `dprod:scheduleExpression` | | Yes | | | | | | | |
| `dprod:scheduleTimeZone` | | Yes | | | | | | | |
| `dprod:subjectOfDuty` | Yes | | | | | | | | |
| `dprod:objectOfDuty` | Yes | | | | | | | | |
| `dprod:acceptsOffer` | | | | | Yes | | | | |
| `dprod:effectiveDate` | | | | Yes | Yes | | | | |
| `dprod:expirationDate` | | | | Yes | Yes | | | | |
| `dprod:operandSource` | | | | | | Yes | | | |
| `dprod:operandProperty` | | | | | | Yes | | | |
| `dprod:not` | | | | | | | Yes | | |

\* `dprod:schedule` has no OWL domain and may be used by other resources. The
table shows the duty use whose operational semantics are defined by this profile.

---

## 7. Profile Constraints

DPROD Contracts restricts certain ODRL features:

| Feature | Status | Reason |
|---------|--------|--------|
| `odrl:conflict` | Defaults to `odrl:prohibit` at profile level; a policy may override | Prohibition wins unless a policy declares its own `odrl:conflict`; the default is declared once in `dprod-contracts-prof.ttl`. This deviates from ODRL §2.10 (§8.1) |
| `odrl:xone` | Rejected | Noted as future extension |
| `odrl:remedy` | Rejected | Noted as future extension |
| `odrl:consequence` | Rejected | Noted as future extension |
| `odrl:Ticket` | Not used | Not applicable to data governance |
| `odrl:Request` | Rejected (support deferred) | Offer-Request-Agreement semantics are undefined; accepting it would imply unsupported semantics. |
| `odrl:assignee` (on Duty) | Replaced by `dprod:subjectOfDuty` | `dprod:subjectOfDuty rdfs:subPropertyOf odrl:function` -- avoids role overloading on duties (§8.2) |
| `odrl:inheritFrom`, `odrl:inheritAllowed` | Rejected | Restriction of ODRL §2.9; versions and accepted offers are lineage only (§8.4) |
| `odrl:refinement` (on an action) | Supported on duty actions as an agreed term; rejected on permissions and prohibitions | A duty's refinement states what it requires (ODRL 2.2 §2.6.3), while its `odrl:constraint` says when it applies. Evaluators match the action alone, so an unevaluated refinement would change what a permission grants or a prohibition forbids |
| `odrl:AssetCollection` | Supported with explicit membership | Assets and nested asset collections use `odrl:partOf`; `odrl:source` and collection refinement are rejected |
| `odrl:PartyCollection` | Supported with explicit membership | Parties and nested party collections use `odrl:partOf`; `odrl:source` and collection refinement are rejected |

DPROD contracts reject odrl:Request because Offer-Request-Agreement semantics are undefined; support is deferred. An `odrl:Request` MUST fail SHACL validation until the profile defines how it relates to `odrl:Offer` and `odrl:Agreement` and what evaluator behavior follows.

## 8. Relationship to ODRL 2.2

DPROD Contracts is an ODRL 2.2 profile ([ODRL Information Model](https://www.w3.org/TR/odrl-model/) §3). The choices below are deliberate. Each names the ODRL clause it relates to and says whether it extends, restricts or deviates from it.

### 8.1 Default conflict strategy (ODRL §2.10) — deviation

The profile declares `odrl:conflict odrl:prohibit` in `dprod-contracts-prof.ttl`, so a policy that declares no strategy resolves a permission and a prohibition that both match in favour of the prohibition. ODRL §2.10 makes `odrl:invalid` the default when no strategy is declared and lets a profile add strategies, not change the default. This is therefore a deviation, not an extension.

The profile keeps `odrl:prohibit` as its default for backward compatibility. We advise against relying on it: the prohibit strategy silently suppresses permissions whenever any prohibition overlaps them, which makes outcomes hard to reason about. Policy writers should avoid overlapping permissions and prohibitions, or set `odrl:conflict` explicitly on the policy.

### 8.2 Duty parties (ODRL §2.6.3) — profile property

ODRL lets a duty carry its own `odrl:assignee` (the party that must perform it) and `odrl:assigner` (the party that set it). DPROD uses `dprod:subjectOfDuty` and `dprod:objectOfDuty` instead:

| DPROD | Closest ODRL reading |
|-------|----------------------|
| `dprod:subjectOfDuty` | The duty's assignee: the bearer, who must perform the action |
| `dprod:objectOfDuty` | The beneficiary: the party the duty is owed to or who receives its result |

Policy-level `odrl:assigner` and `odrl:assignee` name the provider and the consumer of the whole agreement. Reusing the same properties on duties would make the provider the assigner of the agreement and the assignee of its own delivery duty. In a `dprod:DataOffer` there is no policy assignee yet: a consumer duty leaves `dprod:subjectOfDuty` out and is borne by whichever party accepts the offer (the contract's assignee) or, when the offer is evaluated directly, by the requesting agent (formal semantics §3.2). A provider duty names the provider. Both properties are sub-properties of `odrl:function`, so a core ODRL processor still sees a party function on the duty.

### 8.3 Duty state on duty instances (ODRL §2.6) — profile property

`dprod:dutyState` has domain `odrl:Duty`, but it is not part of a contract. It records the evaluator's output for one duty instance (formal semantics §4.1 and §5): a scheduled occurrence, or a per-target copy of a duty. The formal semantics computes state at evaluation time; no author sets it, and an offer or contract never states it. Duty instances are evaluator objects, not rules of the agreement, so an evaluator that keeps them writes them outside the policy graph, as the lifecycle and versioning example describes.

### 8.4 Policy inheritance (ODRL §2.9) — restriction

`odrl:inheritFrom` and `odrl:inheritAllowed` are rejected by SHACL (§5), a restriction of ODRL §2.9. `prov:wasRevisionOf` between versions and `dprod:acceptsOffer` from a contract to its offer record lineage only: no rule passes along either link. A contract restates the rules of the offer it takes over (§4.4).

### 8.5 Deadlines and time constraints (ODRL §2.5) — profile property

`dprod:deadline` is not an ODRL constraint and does not limit when a rule applies. It sets the fulfilment window of a duty: on a scheduled duty an `xsd:duration` measured from each occurrence, and on any other duty a duration measured from activation or a fixed `xsd:dateTime` (§4.2). To limit when a rule applies to an absolute time, use an `odrl:Constraint` on `odrl:dateTime` with `odrl:lteq` (or `odrl:gteq`). A retention period after which a duty such as deletion applies is a duty condition on `odrl:delayPeriod`, not a deadline.

### 8.6 Operand bindings on ODRL left operands (ODRL §2.5.1) — profile property

`dprod:operandSource` and `dprod:operandProperty` are statements about a left operand IRI, not about one policy. Placed on a core ODRL left operand such as `odrl:delayPeriod`, they become global facts as soon as graphs are merged: two policies that bind the same core operand differently give it two sources, and both fail validation. Bind profile-minted or enterprise-minted left operands instead (for example `ex:retentionAge`), declared once in a vocabulary the policies share. The profile vocabulary binds one core operand itself, `odrl:dateTime` to the evaluation clock (§3.4); that is intentional, because every evaluation context has exactly one clock.

### 8.7 Rule-level target (ODRL §2.7.1) — composition rule

ODRL §2.7.1 says a policy-level `odrl:target` is replicated to the rules of a compact policy. DPROD adds a composition rule: a rule that declares its own `odrl:target` keeps it, and the policy target is not combined with it (formal semantics §3.4).

### 8.8 Custom actions (ODRL §3.1, §3.3) — profile requirement

An action that is not in the ODRL Core Vocabulary MUST be declared as an `odrl:Action` with `odrl:includedIn` in a profile the policy declares, ODRL §3.1 and §3.3. Action matching follows the `odrl:includedIn` hierarchy (formal semantics §11.2), so an undeclared action matches only itself.

### 8.9 Logical negation (ODRL §2.5.2, §3.3) — extension

`dprod:not` is a unary logical operand added by the profile, as ODRL §3.3 allows. It is declared `rdfs:subPropertyOf odrl:operand`. The value is a singleton RDF list, written as `dprod:not ( ex:constraint )` in Turtle or with an explicit `@list` in JSON-LD. A core ODRL processor that does not know this profile will not understand it.

### 8.10 Policy subclasses (ODRL §3.3)

ODRL §3.3 requires a profile's new policy subclasses to be disjoint from the ODRL policy subclasses they do not specialise. `dprod:DataOffer` and `dprod:DataContract` are `owl:disjointWith` `odrl:Privacy`, `odrl:Request`, `odrl:Ticket` and `odrl:Assertion`, and with each other.

---

**Version**: 0.7 | **Date**: 2026-10-13
