# Commercial · organization pilot

Start with a fictional rehearsal. Maple Transit publishes service notices. The operator decides whether to dispatch a vehicle. That boundary matters to engineering, sales and support alike.

```sh
python -m brain init ../maple --name Maple --edition commercial --example
cd ../maple
python -m brain context "Offer a pilot" --project example-project --use-case sales
python -m brain context "Brief a new dispatcher" --project example-project --use-case onboarding
python -m brain context "Review timetable validation" --project example-project --use-case engineering-handoff
```

Sales should recover the permitted offer and exclusions, onboarding should recover a rehearsal procedure, and engineering should see the validation decision and handoff. Check the cited source and approval. Delete nothing to turn a rehearsal into a production brain. Initialize another empty instance.

## Before the first real pilot

1. Obtain written authorization from the responsible organization for the pilot, permitted data, operator, client accounts, processing locations and retention. Appoint an owner and independent reviewer. Identify the smallest common audience.
2. Create an **organization-owned** private repository per audience with [these controls](security.md). A shared company brain can hold approved copy. Customer research, restricted engineering, legal or people operations may require separate repositories. No automatic synchronization. Only promote a separately reviewed, sanitized summary into a wider audience.
3. From the trusted distribution run `python -m brain init ../org-brain --edition commercial --name Studio --owner YOUR-ORG --repository YOUR-ORG/YOUR-REPO --contributions review`. Follow [private bootstrap](quickstart.md#connect-github). Preflight checks GitHub organization ownership and exact destination. Governance must still verify that this is the right organization.
4. Start with one product. Ask the authorized reviewer for a company identity, product scope, approved positioning and prohibited promises. Store identity and strategy with exact sources. Scope sales and marketing separately. Record brand references, visual identities, writing examples, engineering decisions, incident procedures and a new-starter checklist as approved. Assign review dates for time-sensitive claims.
5. Require branch review and independent validation. Only the designated authority can confirm positioning or brand changes. Treat customer observations as evidence. Test with separate identities. Verify a revoked or unauthorized account cannot clone. Confirm that no agent can write directly to main or approve itself.

Pilot exit requires a new agent to cite the correct approved claim and boundary, an engineer to recover a decision and open handoff, an authorized reviewer to accept a contribution and another session to see it. If a control is unavailable, restrict writes to a designated maintainer and leave agent contributions as private suggestions. No live organization is enrolled by these examples.
