# Connect an agent

**Portable instruction for an unrelated project**

> Initialize from my Crossgrain brain at [approved private URL] and establish your operational context for [task]. Use accepted main, read AGENTS.md, and cite the SHA and relevant records. Keep the brain separate from the project. Stay read-only and return a proposed handoff privately.

Use only permitted clients, models and data regions. A URL never grants access. Verify the connected account can read the specific private repo. A write requires separate task authorization and a reviewed branch.

## Choose the strongest available access

- **Git with a shell.** Give the agent a clean sibling clone using `git clone --branch main --single-branch URL ../authorized-brain`, or safely fast-forward one. Review the trusted runtime, install the core environment in the brain and follow [Begin a task](quickstart.md#begin-a-task). Use a separate session for each agent. An unrelated repository does not automatically load this brain's instructions.
- **GitHub reader.** Inspect accepted main, pin the commit if supported, read the protocol, profile and knowledge map, search Markdown for the project and context ID, follow typed links and check active state, evidence dates and subsequent handoffs. Cite file paths and the revision actually seen. Label this manual. If the reader cannot verify main, request an approved pinned excerpt.
- **No direct access.** An authorized operator runs the command. Share only reviewed, audience-safe excerpts through an approved channel. Return suggestions privately. Never send credentials, export the whole brain or claim synchronization.
- **Writes.** With explicit authorization, follow [the contribution workflow](quickstart.md#contribute). A tool-only writer can prepare a branch and PR if it supports both. Arrange separate validation with the trusted runtime before acceptance.

## Platform setup

Reviewed against provider documentation on 14 December 2026. These are setup paths. Hosted sessions and OAuth permissions were not exercised in this release.

| Client | Minimal setup |
| --- | --- |
| Local Codex | Open the trusted brain or provide its location to a task in another workspace. Use the shell path above. Codex reads [AGENTS.md](https://developers.openai.com/codex/guides/agents-md/) in scope. Supply [SKILL.md](../brain/skills/crossgrain/SKILL.md) explicitly or install it using the client's [skill support](https://developers.openai.com/codex/skills/) with approval. |
| Codex Cloud | Select an authorized [cloud environment](https://learn.chatgpt.com/docs/environments/cloud-environments) with access to the brain. Prepare dependencies in setup. Clone a second repo only when allowed. If project and brain cannot coexist, use a separate read task and the excerpt route. |
| Devin sessions | Have the admin select the private brain during [repository and environment setup](https://docs.devin.ai/onboard-devin/repo-setup). Verify the session can read it and run the shell protocol from that checkout. Start each session with the portable instruction. |
| Devin Bots | Inspect the Bot's own [connections and secrets](https://docs.devin.ai/work-with-devin/bots/connections). Test read access from a Bot session. Put the read-only task and checkpoint format in the Bot's instructions where available. Start manually before any authorized schedule. |
| Cursor | Open the independent clone and supply the task in Agent. Use [project rules or AGENTS.md](https://cursor.com/docs/context/rules) where supported. For a different project, supply the skill privately. Never commit a confidential URL into project rules. |
| Grok Build | Open the clone in the terminal client. Check [project rule scope](https://docs.grok.com/build/features/project-rules). Use the shell route. For an [Agents Window cloud task](https://docs.grok.com/build/agents-window/cloud-agent/capabilities), verify repo access, setup and artifact visibility. Keep private artifacts out of PR embeds. |
| Grok Code | [Grok Code Fast](https://x.ai/news/grok-code-fast-1) identifies a model. Inspect the actual host for Git, shell or read tools. If only model access is available, use approved excerpts. |
| Grok Bots | Put the read-only checklist in a private [skill](https://docs.grok.com/grok-bot/skills-routines-and-automations). Use a verified connection or operator brief. Enable a routine only after separate authorization. [MCP support](https://docs.grok.com/grok-bot/mcp) alone supplies no repository access. |
| ChatGPT | Select the brain in the authorized [GitHub app](https://help.openai.com/en/articles/11145903-connecting-github-to-chatgpt). Use the reader route. Treat this connection as read-only. Check indexing and commit freshness separately. |
| Dots | Verify available [computers and apps](https://learn.chatgpt.com/docs/dots/computers-and-apps) for that dot. Give it the portable instruction in a private task. Use an approved reader or delegated shell only if available. [Task memory](https://learn.chatgpt.com/docs/dots/tasks-and-memory) cannot verify Git freshness. |
| Other clients | Test one read of the authorized profile and one cited record. Choose Git, reader or excerpt based on demonstrated capabilities. |

The optional HTTP/MCP lab uses separate bare scopes, authentication and loopback transport. It does not serve ordinary private checkouts. Do not expose a localhost server, add a tunnel or assume arbitrary remote MCP works.

## Rehearse without real information

Use the [three synthetic brains](quickstart.md). In each one run `python -m brain context "TASK"` with the indicated filters. For accepted context use `agent` with `--at` and a synchronized pin.

| Task | Brain and scope | Check |
| --- | --- | --- |
| Local engineer hands off to cloud, or a fresh agent joins | Builder, `--project harborlight --use-case engineering-handoff` | Read `pier-handoff` and the latency decision. Return the blocker and propose one follow-up. |
| Designer chooses the right identity | Builder, compare `exhibit-poster` and `technical-report` on Harborlight | Distinct identities. Check applicability before reuse. |
| Assistant plans Sunday | Personal, `--project example-project --use-case reading` | Reading goal, notebook style and open commitment |
| Marketing drafts product messaging | Commercial, `--use-case marketing` | Separate approved positioning from a single interview |
| Sales prepares a discovery call | Commercial, `--use-case sales` | Respect the claim boundary. No automatic outreach. |
| Researcher resumes a trial | Compatibility preset `--edition research --example`, query `condensation` | Report incompatible outcomes and the control needed before pooling |
| Persistent bot tracks outstanding work | Personal reading project or Commercial engineering handoff | On each authorized run, fetch main, compare the last accepted SHA, report only open changes privately and propose a linked handoff. Skip unchanged evidence. |

A local handoff test with multiple Git clones appears in the distribution's `tests/test_release.py`. It cannot certify a provider connection.
