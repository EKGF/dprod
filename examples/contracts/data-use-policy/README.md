Not every rule about data is a contract between two parties. An organisation also has standing rules: who may read employee data and for what purpose, what must be logged, what may never be done. These are expressed as an `odrl:Set`, an ODRL policy with no assigner or assignee, and evaluated by the same DPROD evaluator as a contract. The profile's default conflict rule applies: a prohibition wins over a permission that matches the same request.

The HR data access policy shows the constraint patterns a policy writer typically needs:

- **Purpose**, with the example's own `ex:requestPurpose` operand, which reads the purpose the requester states as `odrl:purpose` on the request. The binding is declared on an operand the example mints, not on ODRL's `odrl:purpose` term itself.
- **Role**, through the permission's `odrl:assignee`.
- **Classification**, so the audit-logging duty applies only to confidential data. Its target is the access log, not the employee data, so it is stated explicitly.
- **Set membership**, with `odrl:isNoneOf` and a list of values.
- **Logical combination.** An `odrl:LogicalConstraint` with `odrl:and`, and DPROD's `dprod:not` for negation: model training is forbidden unless the environment is the isolated one.
- **Retention**, as a duty to delete that applies once the data has been kept for at least 7 years: an `odrl:gteq` constraint on the example's own `ex:retentionAge` operand.

The audit-logging duty's `ex:log` is not an ODRL action, so it is declared as an `odrl:Action` with `odrl:includedIn odrl:inform` where it is used.

Every operand a policy reads must say where its value comes from. Each is declared the first time it is used, with one `dprod:operandSource` and one `dprod:operandProperty`; later uses just name it.

Which source an operand uses follows from who knows the fact. Only the requester can say why and where it is reading, so `ex:requestPurpose`, `ex:environment` and `ex:processingMode` come from the request. The platform already holds the data's classification and how long it has been kept, so `ex:classification` and `ex:retentionAge`, how long the data has been kept, come from the state snapshot. The calling system assembles both before it calls the evaluator. A request that leaves out a fact a matching rule needs gets an evaluation failure, never a quiet permit.
