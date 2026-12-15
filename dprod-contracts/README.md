# DPROD Data Contracts: Deterministic Policy Language for Data Governance

The contracts profile identifier is [`https://ekgf.org/dprod/spec/develop/contracts/profile/`](https://ekgf.org/dprod/spec/develop/contracts/profile/).
Policies declare this IRI with `odrl:profile`. It identifies the contracts profile;
the DPROD ontology and term namespace remain `https://ekgf.org/dprod/spec/develop/`.

**An ODRL 2.2 profile with deterministic evaluation semantics for data governance.**

---

## What This Is

DPROD Contracts is an ODRL 2.2 profile. It uses ODRL terms for all standard constructs (Permission, Duty, Prohibition, Agreement, etc.) and only adds extensions where ODRL 2.2 leaves behavior undefined:

1. **Explicit duty state**: Pending -> Active -> Fulfilled/Violated, computed by an evaluator
2. **Bilateral agreements**: Both assigner and assignee may have duties
3. **Deterministic evaluation**: Total functions, no undefined states — an
   unprocessable schedule freezes its duty and gives `Failure` with an explicit
   error instead of a `Permit` (formal-semantics §5.2, §7.2); it never yields
   an undefined outcome or a silent violation
4. **Formal verification target**: Amenable to Dafny, Why3, Coq
5. **Structured operand resolution**: one-hop bindings over normalized request, state, and context nodes
6. **Reusable schedules**: identified `dprod:Schedule` resources with pluggable,
   exact formats such as RFC 5545 and POSIX crontab

DPROD Contracts is **specification-first**. The semantics document defines what any conformant implementation must do. Every DPROD policy is a valid ODRL 2.2 policy.

---

## Quick Start

See [examples/](examples/) for complete working policies:

- [data-contract.ttl](examples/data-contract.ttl) -- DataOffer, DataContract, bilateral duties
- [data-use-policy.ttl](examples/data-use-policy.ttl) -- Role-based access, purpose constraints
- [odcs.ttl](examples/odcs.ttl) -- An ODCS v3.1.0 contract translated to DPROD; [odcs.md](examples/odcs.md) compares the two
- [baseline.ttl](examples/baseline.ttl) -- Nine offers and two contracts covering schedules, quality SLAs and display rights

---

## What DPROD Contracts Adds to ODRL 2.2

| Extension | ODRL 2.2 | What DPROD Adds |
|-----------|----------|-----------------|
| Duty state | Undefined | Pending -> Active -> Fulfilled/Violated |
| Bilateral duties | Unilateral (assignee only) | Assigner duties + assignee duties |
| Conflict resolution | Configurable; default `odrl:invalid` | Profile default: Prohibition > Permission (a deviation from ODRL §2.10, kept for backward compatibility); per-policy override allowed |
| Evaluation order | Undefined | Order-independent; errors never fail open |
| Operand resolution | Implicit | Explicit source + property bindings over normalized inputs |
| Scheduling | -- | Reusable `dprod:Schedule` resources with format-specific expressions and per-instance `deadline` |
| Contract types | -- | `DataOffer` (subclass of Offer), `DataContract` (subclass of Agreement) |

**Note**: DPROD Contracts is an ODRL profile, not a parallel vocabulary. Standard ODRL processors can parse DPROD policies; DPROD-aware evaluators also compute duty state, return the duties of both parties, and evaluate deterministically. DPROD declares what a policy grants, forbids and obliges; enforcing it is up to the systems that act on the decision.

---

## Design Principles

### 1. Specification Precedes Implementation

The [formal semantics](docs/formal-semantics.md) is the normative reference.

### 2. Total Functions

Every evaluation terminates with a defined result:

```
Eval : Request × Set<Policy> × Σ × WorldSnapshot → Success(Result) | Failure(EvaluationError)
```

### 3. Bilateral Agreements

Agreements return duties for **both** parties:

```
Result = {
    decision: Permit | Deny | NotApplicable,
    grantorDuties: Set<Duty>,    // Duties on the grantor (data provider)
    granteeDuties: Set<Duty>,    // Duties on the grantee (data consumer)
    violations: Set<Duty>,
    inputProvenance: Provenance,
    explanation: Explanation
}
```

### 4. Authored Status and Computed State Are Separate

An evaluator computes the state of a duty:

```
         condition true
Pending ──────────────> Active
                         │  │
          action done    │  │  deadline passed
                         ▼  ▼
                   Fulfilled  Violated
```

An `odrl:Duty` progresses through evaluator-computed `dprod:dutyState` values. In contrast, a publisher authors `dprod:offerLifecycleStatus`, and a contract-management process authors `dprod:contractLifecycleStatus`. The status properties are sub-properties of the core `dprod:lifecycleStatus`; `dprod:dutyState` deliberately is not. All values are open `skos:Concept` values, so enterprises may use their own taxonomies. DPROD ships two optional schemes: `dprod:DutyStateScheme` for the four duty states above, and `dprod:DataContractLifecycleStatus` for authored offer and contract statuses (draft, published, in force, withdrawn, superseded, expired). Only duty state has transitions.

### 5. Structured Operand Resolution

Every operand selects one normalized source and one direct property. DPROD does
not evaluate policies: an external evaluator does, and the calling system that
asks it for a decision flattens policy-relevant facts onto the request and state
nodes before evaluation:

```turtle
# Direct property on the normalized authorization request
ex:environment
    dprod:operandSource dprod:requestSource ;
    dprod:operandProperty ex:environment .

# Asset facts the platform holds go on the immutable world snapshot
ex:timeliness
    dprod:operandSource dprod:stateSource ;
    dprod:operandProperty ex:timeliness .

# Direct property on the immutable world snapshot
ex:marketOpen
    dprod:operandSource dprod:stateSource ;
    dprod:operandProperty ex:marketOpen .

# Built-in context value
odrl:dateTime
    dprod:operandSource dprod:contextSource ;
    dprod:operandProperty dprod:clock .
```

Missing, multiple, or ill-typed values are evaluation errors. Resolution never
traverses nested RDF, queries a live external graph, or turns missing runtime
data into an ordinary false constraint.

---

## Repository Structure

```
dprod-contracts/
├── dprod-contracts.ttl              # Core ontology (ODRL profile extension)
├── dprod-contracts-shapes.ttl       # SHACL validation shapes
├── dprod-contracts-prof.ttl         # DXPROF profile declaration
├── validate.py                      # Parse and SHACL-validate the examples
├── examples/
│   ├── data-contract.ttl            # Complete contract example (with schedule)
│   ├── data-use-policy.ttl          # Access control example
│   ├── odcs.ttl                     # ODCS v3.1.0 contract translated to DPROD
│   ├── odcs.md                      # ODCS vs DPROD Contracts comparison
│   └── baseline.ttl                 # Comprehensive test data (9 offers, 2 contracts)
├── tests/                           # Profile, shape and documentation tests
└── docs/
    ├── overview.md                  # What is DPROD Contracts? (start here)
    ├── specification.md             # Technical vocabulary reference
    ├── term-mapping.md              # Business term -> property mapping
    ├── formal-semantics.md          # Formal semantics (normative)
    ├── contracts-guide.md           # Data contract authoring guide
    └── policy-writers-guide.md      # Data use policy authoring guide
```


---

## Namespaces

| Prefix | Namespace | Role |
|--------|-----------|------|
| `odrl:` | `http://www.w3.org/ns/odrl/2/` | Primary -- all standard constructs |
| `dprod:` | `https://ekgf.org/dprod/spec/develop/` | Extensions (State, deadline, Schedule, DataOffer, DataContract, EvaluationContext, operand bindings) + domain-specific actions, operands, and concept values; collection membership reuses ODRL |

---

## Conformance

An implementation conforms to DPROD Contracts if:

1. It accepts policies that validate against `dprod-contracts-shapes.ttl`
2. It uses `odrl:Permission`, `odrl:Duty`, `odrl:Prohibition`, `odrl:Agreement` for standard constructs
3. Its evaluation function produces identical results for identical inputs
4. All functions are total (no undefined behavior); unprocessable schedules freeze the affected duty and surface an explicit error, and are never treated as empty schedules or violations
5. State transitions match the operational semantics
6. Agreement evaluation returns duties for both assigner and assignee

---

## References

- [ODRL 2.2 Information Model](https://www.w3.org/TR/odrl-model/)
- [W3C Market Data Profile](https://www.w3.org/2021/md-odrl-profile/v1/)
- [W3C ODRL Profile Best Practices](https://www.w3.org/community/reports/odrl/CG-FINAL-profile-bp-20240808.html)

---

**Version**: 0.7 | **Date**: 2026-10-13
