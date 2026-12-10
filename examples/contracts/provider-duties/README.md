Most of what a data contract promises is expressed as duties on the provider. DPROD needs no new rule type for this: each is an ordinary `odrl:Duty` in the offer's `odrl:obligation`, with `dprod:subjectOfDuty` naming the provider as the party that must act. Four patterns cover almost every service-level commitment:

- **Delivery.** `dprod:schedule` (an identified `dprod:Schedule`, here an RFC 5545 rule with its start time and timezone) says when each delivery is due and `dprod:deadline` how long after that the provider has to deliver.
- **Schema conformance.** The duty is about the schema, not the data, so it states its own `odrl:target` instead of inheriting the offer's.
- **Change notification.** The provider must notify consumers of schema changes at least 14 days before they take effect. The notice period is what the duty requires, so it refines the `ex:notify` action with `odrl:gteq` on the example's own `ex:noticeGiven` operand: how far ahead of the change it announces the notification was given. Its binding reads `ex:noticeGiven` from the state snapshot, where the change process records it. The binding is declared on an operand the example mints, never on a core ODRL operand.
- **Quality.** A conformance duty whose action carries an `odrl:refinement`: the provider conforms to the risk metrics schema with data that is real-time. In ODRL a refinement narrows the action, so it states what the duty requires. A duty's `odrl:constraint` says something else: when the duty applies, as in the data use policy's duty to delete data once its retention period has passed. The refinement's left operand is declared where it is used: `dprod:operandSource` and `dprod:operandProperty` name `ex:timeliness` in the state snapshot, where the platform records how fresh the delivered data is.

Consumer duties use exactly the same construct, minus the subject.

`ex:deliver`, `ex:conformTo` and `ex:notify` are not ODRL actions, so each is declared as an `odrl:Action` with `odrl:includedIn` naming the ODRL action it narrows, the first time it is used.

