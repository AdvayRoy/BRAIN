# Help me initialize my Crossgrain brain

Use this short conversation in any authorized session. Keep sensitive details out of the public distribution and unrelated workspaces.

1. **Whose repository is this, and who may read its entire history?** Offer Personal for an individual, Commercial for an organization or Builder for project work. Separate audiences get separate repositories. Confirm the intended account and permission to initialize locally. No agent, app or remote is connected by setup.
2. **What should it help with first?** Offer a neutral name, defaults and a skip. Ask for just one useful starting point. Personal might compare two pieces of writing or save a routine. Builder might name a project, one decision and the next test. Commercial starts with the responsible organization, one product and an approved claim. Leave missing context unknown.
3. **Who will use it?** Optionally list expected agents, desired domains and how they should contribute. Default to private suggestions. Offer read-only use or reviewed branches. These fields describe expectations. Actual credentials, review and permissions live outside the records.
4. Show the proposed profile and exact first record, source, scope and confidence. Ask before storing actual content. An inferred preference stays a hypothesis. Use `start` interactively or run `init` below in the trusted distribution. Use the owner's explicit answers only. Stop before any unapproved import, connection, remote creation or upload.

```sh
python -m brain init ../studio --name Studio --edition builder --agent editor --contributions suggest
cd ../studio
python -m brain check
```

`--agent` and `--domain` repeat. `--owner`, `--purpose`, `--guidance` and `--repository OWNER/NAME` are optional. `--contributions` accepts `suggest`, `read-only` or `review`. Use `python -m brain configure` later to add domains or change the profile. Review edits in `brain.json`. The older `research` and `custom` presets remain available. `enterprise` is supported for existing installations.

## First useful retrieval

If empty, ask “What would you like the next agent to know?” With permission, use `python -m brain teach` or record one project. Here is a fictional local rehearsal.

```sh
git switch -c draft/first
python -m brain record coast --kind project --title "Coast atlas" --actor editor --source synthetic:plan --body "A field atlas for walkers." --stage running --summary "Map proof ready" --next-action "Check the legend outdoors"
python -m brain check --base HEAD
python -m brain context "Resume the Coast atlas" --project coast
git add knowledge/coast.md
git diff --cached
```

Show the result with its source and uncertainty. A working-tree brief is a preview. Have the owner review and accept the draft before treating it as shared. For a private remote follow the [quickstart](quickstart.md#connect-github). For company setup, collect the approved brand, communication, engineering and review rules incrementally with [the pilot guide](commercial.md).
