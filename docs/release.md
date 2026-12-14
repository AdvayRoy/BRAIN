# Crossgrain 1.1.0-rc.2

**Change agents. Keep your place.**

The public repository remains `AdvayRoy/BRAIN`. The command stays `python -m brain`. Existing Markdown and profiles remain readable. The [launch film and original kit](https://github.com/AdvayRoy/BRAIN/releases/tag/v1.1.0-rc.1) remain available as historical assets. The film predates the three-edition menu.

## Changes since RC1

- Personal, Commercial and Builder share one runtime. Research and Custom remain configurable presets. Existing Enterprise profiles still load. New fictional rehearsals cover reading commitments and organization-approved positioning.
- Initialization uses a digest-checked distribution list, new Git history and no remote. Public distribution writes are guarded. Commercial destination checks require a private organization repository.
- `agent --at SHA` verifies a clean synchronized local pin. A brief now includes applicable procedures, contribution expectations, structured choices and warnings about later evidence. `context` remains available for offline previews. `recall --mode lexical` gives a comparison baseline.
- Optional offline Graphify acquisition turns selected committed Python calls into one source-linked finding. No automatic import, retained symbol graph or new core dependencies.
- [Runtime-only update](security.md#upgrade-an-existing-instance) stages a patch on a maintenance branch without merging public history. Upgrade readers before storing records with new optional fields. Older strict parsers may reject them.

The Khala foundation, Git records and immutable evidence, associative retrieval, temporal gates, feedback, conflict detection, existing scoped lab, Observatory and original licenses are retained. The release introduces no training step or hosted service. Profiles, retrieval filters and metadata never grant access.

## Distribution checklist

1. Review the public-only diff against accepted main. Check the manifest, example records, skill, notices, brand assets and any staged archives. Run secret scans. Keep personal data, trials and organization material out of commits, issues, CI and assets.
2. From a fresh clone with Git and CPython 3.13 run the commands below. Review the [optional acquisition measurements](graphify.md). Exercise all three examples and an independent empty instance from [quickstart](quickstart.md).
3. Verify the public target, owner approval, protected main, authorized reviewers, status checks and release permissions. Keep GitHub template mode off for this mixed demo tree. The supported clean template is `start` or `init`. Updating a private brain is a separate owner action.
4. After publication authorization only, submit the reviewed release branch. Verify the accepted tree and test results again after review. Tag that exact commit `v1.1.0-rc.2`. Publish a **prerelease** with the clean source archive, matching checksums and optionally the synthetic Observatory. Never retag RC1 or replace previous assets. Verify anonymous downloads, checksums and the README links. A stable release requires its own decision.
5. Real cloud-agent trials, private account controls, organization pilot approval, naming clearance and broader platform testing remain operator checks. No new accounts, services or permissions are required by local tests.

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m pip install --only-binary=:all: -r requirements-graphify.txt
python -m pip check
python -m brain check
python -m unittest discover -s tests -v
python -m tools.graphify_trial
python -m brain observe --tour
git status --short
```

Without the optional extra the Graphify success test skips. With core only, use the checkout commands and local trials. The full lab suite also requires `requirements.txt`. See [historical Genesis checks](genesis.md) and [the security guide](security.md).
