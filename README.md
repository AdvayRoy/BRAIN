# Crossgrain

**Change agents. Keep your place.**

Give the next agent the reason for a decision, the right visual identity and the work still open. Crossgrain keeps that context in a private GitHub repository you own. Markdown holds the evidence. A local command follows the links and prepares a short brief with sources. Reviewed Git changes carry it forward.

[![Watch the Crossgrain launch film](docs/identity/film.jpg)](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain.mp4)

[Launch film · 47 s](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain.mp4) · [4K poster](https://github.com/AdvayRoy/BRAIN/releases/download/v1.1.0-rc.1/Crossgrain-4K.png) · [RC2 notes](docs/release.md) · [Visual identity](docs/identity/IDENTITY.md)

The original film shows the earlier five-profile setup. Today you choose from three editions, all using the same runtime.

| Choose | What the next agent can recover |
| --- | --- |
| **Personal** | Your writing style, reading notes, routines, goals and commitments |
| **Commercial** | Approved positioning, brand rules, technical standards and handoffs in an organization-owned repo |
| **Builder** | Project state, architecture, design references, experiments and decisions |

## Start with an agent

> Help me initialize my Crossgrain brain. Read the [onboarding guide](docs/onboarding.md). Start locally, offer one useful thing to remember and ask before importing data or connecting anything.

This public repository contains fictional examples. **Keep your knowledge in an independent private repository.** Avoid public forks. Each audience needs its own brain.

## Try it in a terminal

Use Git and CPython 3.13. Review the release before executing it.

```sh
git clone https://github.com/AdvayRoy/BRAIN.git crossgrain
cd crossgrain
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-core.txt
python -m brain context "Harborlight exhibit poster"
python -m brain context "Harborlight technical report"
```

See how the two tasks select different visual systems. Try `python -m brain desk --tour` for the optional Observatory. Then create your own brain from the distribution.

```sh
python -m brain start ../my-brain
cd ../my-brain
python -m brain check
python -m brain context "First practice"
```

Skip any optional question. `start` creates independent history with no remote. If you skipped the first practice, add a choice with `python -m brain teach`. [Connect a private origin](docs/quickstart.md#connect-github) after review. No Crossgrain account, hosted service, external database or model key is required. Authorized agents work from separate clones even while your computer is off.

## Put the next agent to work

> Initialize from my Crossgrain brain at [private URL] and establish your operational context for [task]. Follow AGENTS.md at accepted main. Cite the applicable records and uncertainties. Return any proposed handoff privately for review.

A URL identifies the repository. Grant access separately. Agents with Git and Python run `brain agent` at the synchronized SHA. A reader with GitHub tools can follow Markdown links manually. Changes go through a task branch and independent review.

- [Quickstart and everyday commands](docs/quickstart.md) · [Teach taste and style](docs/personalization.md) · [Owner guide](docs/using-brain.md)
- [Agent setup by platform](docs/interoperability.md) · [Reusable skill](brain/skills/crossgrain/SKILL.md) · [Commercial pilot](docs/commercial.md)
- [Security and updates](docs/security.md) · [Optional Graphify acquisition](docs/graphify.md) · [How recall works](docs/connectome.md) · [Separate scoped lab](docs/operations.md)
- [Original code · Apache 2.0](LICENSE) · [Khala attribution](brain/_vendor/khala/UPSTREAM.md) · [Khala license](brain/_vendor/khala/LICENSE) · [Inter](brain/Inter-LICENSE.txt) · [Launch assets](https://github.com/AdvayRoy/BRAIN/releases/tag/v1.1.0-rc.1)
