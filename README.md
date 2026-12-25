# AI Agent Security and Governance

**A $250 refund has an approval record. The same person requested and approved it. Should the support agent keep working?**

I would suspend refund authority, check whether the payment settled and keep ticket lookup available only if the two permissions can be separated. This project shows how the evidence behind that decision changes when an agent gains new tools, loses its sponsor or moves to a different provider.

[Open the agent register](https://justinrlew.github.io/ai-agent-security-governance/) · [Watch the 36-second walkthrough](https://justinrlew.github.io/ai-agent-security-governance/walkthrough.mp4) · [Read the decision standard](standard.md)

![Meridian agent register and the disputed refund](https://justinrlew.github.io/ai-agent-security-governance/overview.png)

## Try the review

1. Start with **A01**. Open **Source** to compare the refund and approval. Both show u2. Times are illustrative hours on the same day.
2. Choose **Independent approval on a new test**. The case becomes eligible for human review. Switch to **Amount changed after approval**. The new reviewer approved $80, but the request is for $250.
3. Select **A09** and choose **Remediation claimed**. The business owner marked two findings fixed. Sending remains on hold until the independent retest.
4. Open **Reviewer note**, select a next step and explain which evidence you need. **Export review** saves a JSON record containing the original case, selected alternative and your note. Replays never overwrite the original register.

![Independent retest required before enabling customer messages](https://justinrlew.github.io/ai-agent-security-governance/retest.png)

## What the reviewer sees

The fictional Meridian AI register has **16 agents and 16 alternative evidence sets**. Of the original cases, three call for suspension, five for blocking a request, four for a hold and one for manual processing. Three are eligible for human review. A recommendation does not execute a tool or authorize deployment.

| Question | Where to look |
| --- | --- |
| Who owns a non-human identity after an employee leaves? | A03 and the revocation receipt |
| Can two agents combine their permissions? | A06 and the overlap between authorized scopes |
| Does an extension make a late review current? | A08 and its date-bound exception |
| What should trigger a fresh security review? | A02, A05 and A12 for autonomy, provider and tool changes |
| Can an owner close a security finding? | A09 and the independent assessment record |

The [common control framework](https://github.com/JustinRLew/enterprise-common-control-framework) supplies 17 control references and their risk limits. A01 reuses refund R2. A03 follows the agent marked for removal. Select **Controls** for the test procedure and accountable risk owner. Confirm actual impact before treating a case alert as a measured appetite breach.

## Reproduce the results

Use Python 3.11–3.13 from the repository root. The builder and unit tests use the standard library.

```bash
python -m unittest -v
python build.py
python -m http.server 8000 --directory site --bind 127.0.0.1
```

Open [localhost](http://127.0.0.1:8000/). The [tests](test_build.py) check approval scope and timing, expired waivers, ownership changes, handoffs, outages and retests. [GitHub Actions](https://github.com/JustinRLew/ai-agent-security-governance/actions) also runs [browser checks](demo.py) and rebuilds the screenshots and video.

```mermaid
flowchart TD
  A[Agent inventory] --> C[Python decision rules]
  B[Events and alternative evidence] --> C
  D[Control references] --> C
  C --> E[Static register and replay]
  E --> F[Human review note and export]
```

- [Inventory](inventory.csv) records sponsors, approved rights, requested rights, tenants and review dates.
- [Evidence](evidence.json) contains simulated events and one-at-a-time alternatives. Each starts from the original record.
- [Decision rules](build.py) retain every triggered reason. The highest-priority disposition appears first.
- [Change review template](.github/pull_request_template.md) asks engineering to document new authority, fallback plans and independent review.

## Limits

This is a training prototype with synthetic records, fixed dates and precomputed decisions. It uses no live model, real tenant, actual payment or security assessment. The review assumes curated inputs. Omitted optional events generally mean the condition was outside the scenario. Do not use these rules as a production authorization service.

A production design would need verified identities behind user IDs, authenticated approvals, complete event feeds, signed retest records, access enforcement at the tool boundary, durable review history and independent sign-off. Notes stay in memory until reload. Do not enter confidential data.
