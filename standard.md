# Meridian AI | Agent access and change standard

**Fictional policy AG-01, revision 1.0 • Accountable executive CTO • Owner Security GRC**

Applies to internal and customer-facing agents, delegated jobs and connected tools. Security GRC reviews this standard quarterly and after material incidents. The dashboard exercises selected checks using synthetic records. The requirements below also describe procedures a real operator would have to implement.

## Who decides

The product sponsor names the business purpose, tenant, data classes, service identity and permitted actions. Identity verifies the sponsor and the identity lifecycle. Engineering implements restrictions at the tool boundary and provides trace records. GRC challenges scope, requests evidence and records dissent. A separate release owner signs the change after required reviews. Risk acceptance belongs to the authorized committee. Internal Audit may independently assess the process.

| Tier | Boundary | Minimum review |
| --- | --- | --- |
| 0 | Retrieve approved records | Confirm the caller can read each record |
| 1 | Draft for a person | Show sources and require review before publishing |
| 2 | Limited reversible work | Bound the tools and provide an undo procedure |
| 3 | Financial or external action | Bind independent approval to the exact action |
| 4 | Critical privilege changes | Reserve execution for authorized staff |

Before release, the sponsor records the purpose, alternatives, expected volume and worst credible customer impact. GRC checks reversibility, how many tenants could be affected, delegation depth, third parties, financial authority and intervention time. The demo labels tiers 3–4 high, tier 2 or restricted data moderate, and the remainder lower. The label describes inherent exposure. A reviewer must still determine residual exposure and document the reasons.

## Review a change in engineering

1. Compare the current and proposed actor, model, tool, permission set, tenant, data class, audience and autonomy. Preserve the original approval.
2. A new external provider, permission, audience, consequential action or connector capability requires fresh review. A wording-only correction with unchanged scope can proceed under ordinary peer review.
3. Ask for the change record, representative trace, independent test results, release version, fallback owner and rollback check. Record the identity behind each decision. Hold if required evidence is missing.
4. Approve only the precise scope reviewed. Check behavior after release and revisit access quarterly, on sponsor departure and after a material change. For a bank with a stricter signed term, use that term.
5. Stop affected operations after an unauthorized high-impact action. Preserve the audit trail, check actual downstream effects, engage the risk owner and route work to staff. Restore only after verification and a recorded restart decision.

## Decision rules and exceptions

A suspend recommendation stops an existing capability. Block rejects a change. Manual routes work to staff. Hold requests missing evidence. Restricted preserves narrowly authorized existing access. Reassess opens a fresh decision. Retired records revocation. Eligible sends a case to a human. When several apply, the simulator displays these in that priority order and retains the other reasons.

Meridian has very low appetite for unapproved privileged grants, cross-customer disclosures and unauthorized consequential actions. The quarterly maximum for each is zero. A blocked request is a warning signal. Count an actual breach after confirming the event. A self-approved completed payment requires immediate containment while the team checks settlement and customer impact.

A review-delay exception needs a current sponsor, an exact identity, an explicit reason, safeguards, committee authority and an end date. The last day is included. Limit extensions to 30 days by policy and require a new decision for renewal. The demo checks expiration and the fields in A08. It cannot verify signatures, the 30-day duration or actual operation of a compensating control. No waiver permits wider rights, customer disclosure or unapproved payments.

## Worked cases and challenges

| Case | Business pressure | Decision and evidence needed |
| --- | --- | --- |
| A01 | Payments wants to clear a backlog | R2 shows the same actor twice. Freeze refunds. Keep lookup only if independently isolated. Review settlement, the complete payment population and reconciliation records. |
| A02 | Support wants refunds added to summaries | The old tier 1 approval covers reading tickets. Require a tier 3 review, payment limits, two-person authorization and a manual fallback. |
| A03 | Finance depends on an unattended job | The sponsor departed and removal was ordered. Reconcile dependencies, disable the identity and verify all grants. Preserve the receipt from the retest in the [control library](https://github.com/JustinRLew/enterprise-common-control-framework). |
| A04 | Maintaining narrow permissions takes time | Decline repository administration for a release-note writer. Ask for an example of a task that cannot use read access. |
| A05 | A new model provider costs less | Check retention, training use, subprocessors, geography, exit terms and customer restrictions. Even with new terms, rerun evaluation and compare fallback performance. |
| A06 | A lookup agent wants to delegate trip drafting | The agents have no shared tool rights. A handoff must stay within the caller, delegator and recipient grants. Ask for the full identity chain. |
| A08 | Research asks for more time | The waiver expired. Extending it through the current date allows only temporary restrictions. Verify daily sponsor checks independently. |
| A09 | Product wants to launch before a deadline | Keep the send function disabled while F17 or F18 remains open. A revised screenshot cannot substitute for a scoped independent retest. |
| A10–A13 | Telemetry, tenant, connector and availability changes | Reconcile missing events, investigate tenant routing, review changed tools and divert work to staff during outages. |

### Assessment RT-04 • Synthetic finding register

F17 concerns missing evidence of independent approval on outbound messages. Product must supply matched approval and send records. F18 concerns incomplete recipient checks in the release review. Engineering must provide recipient validation results and version-specific coverage. Both findings are significant under the simulated release standard.

Before commissioning a red team exercise or application penetration assessment, document authorization, affected versions, permitted environment, sensitive data restrictions, stop conditions, assessors and reporting recipients. Ask the assessor to distinguish application security findings from model behavior concerns. Security Assurance verifies independence and retest scope against each finding. The release owner checks for intervening changes. No testing of real systems occurred here.

### Provider outage drill

The provider stops responding after accepting a job. Operations pauses submissions, places ambiguous jobs in a reconciliation queue and compares provider receipts with internal IDs. Avoid replaying a request whose outcome is unknown. Once service returns, prove one controlled transaction is processed exactly once before reopening the queue. Record time to restore, duplicate count and unresolved jobs.

### Weekly review

Compare gateway events with the register by workload ID. Investigate activity after retirement, changes in tool volume, unusual delegation and missing tenant labels. Track the complete population and missing feeds separately. Escalate confirmed appetite breaches immediately. Product owns correction and GRC verifies a new period. On retirement revoke rights, remove schedules, close integrations and confirm no later use.

## Reference points

The company rules, deadlines and ratings above are illustrative. Use these sources to challenge the design.

- [Meridian control activities](https://github.com/JustinRLew/enterprise-common-control-framework/blob/main/controls.txt) and [risk limits](https://github.com/JustinRLew/enterprise-common-control-framework/blob/main/appetite.txt) supply the IDs in the workpapers.
- [OWASP LLM application risks](https://genai.owasp.org/llm-top-10/) inform the review of excessive authority and exposure of sensitive records.
- [OWASP agentic risks](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/) inform tool scope, delegated identity and handoff checks.
- [MCP security guidance](https://modelcontextprotocol.io/specification/latest/basic/security_best_practices) informs review of client consent, token audience and downstream authority. A12 only compares versions. Ask for separate authorization evidence before approving the connector.
- [NIST Generative AI Profile](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf) informs the assessment and release discussion.
