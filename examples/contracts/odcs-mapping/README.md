The [Open Data Contract Standard (ODCS)](https://github.com/bitol-io/open-data-contract-standard) describes a data contract as a YAML document that bundles schema, quality rules, service levels, team and infrastructure. DPROD Contracts covers a narrower question, the rights and obligations, and leaves schema to DCAT and SHACL and infrastructure to deployment descriptors. The two are complementary. This example translates the policy parts of the ODCS reference document into a DPROD data offer; each rule's label names the ODCS field it came from.

| ODCS | DPROD |
|---|---|
| `kind: DataContract`, `status: active`, `version` | `dprod:DataOffer`, `dprod:offerLifecycleStatus`, `dct:hasVersion` |
| `team` owner | `odrl:assigner` |
| `slaProperties` `frequency` and `timeOfAvailability` | a delivery duty with a daily `dprod:schedule` and a `dprod:deadline`: `09:00-08:00` is 09:00 at UTC-8, so each day's delivery is due by 09:00 in `Etc/GMT+8` |
| `slaProperties` `generalAvailability` and `endOfSupport` | `dprod:effectiveDate` and `dprod:expirationDate` |
| `quality` `nullValues mustBe 0`, `schedule: 0 20 * * *`, `scheduler: cron` | a conformance duty whose action is refined by completeness, with a POSIX crontab `dprod:schedule` |
| `slaProperties` `retention` | a duty to `odrl:delete`, that applies once `ex:retentionAge` is `odrl:gteq` the retention period |
| `roles` with `access: read` | an `odrl:Permission` for the role's party |
| `description.limitations` | an `odrl:Prohibition` on use for buyer analytics |

ODCS fields that are workflow or operations rather than policy, such as approver chains, severity and `servers`, have no counterpart and stay in ODCS.

ODCS gives the cron schedule no timezone; the example takes UTC-8 from the contract's own dates and states it, since a crontab schedule must declare one. `ex:deliver` and `ex:conformTo` are declared as `odrl:Action`s with `odrl:includedIn` where they are first used.

The quality and retention duties read `ex:completeness` and `ex:retentionAge` from the state snapshot, not the request: they are facts the platform measures about the data, and a requester cannot vouch for them. The limitation reads `ex:requestPurpose` from the request, because only the requester can say why it is reading. `dprod-contracts/examples/odcs.ttl` translates the whole ODCS document; this offer is the same artifact, cut down to one rule of each kind.
