# Teach a choice, including where it stops

Ask an authorized agent to compare two references. For a screenshot, image, website, film, typography specimen, brand guide, writing sample or prior work, grant access only to the material and processing you intend. Cite a stable asset ID, revision or permitted URL and a page, region or timecode. Files stay at their source. Crossgrain records the interpretation. It does not open references or call a model.

> Describe the differences you can actually observe. Ask which I prefer, why, where it applies and one exception. Show me the proposed records before saving them. Keep an inference separate from my confirmed choice.

Use `python -m brain teach` for a guided comparison. For repeatable structure use `--attribute key=value`. Up to 16 distinct lowercase keys can describe medium, typography, color, composition, layout, contrast, density, spacing, texture, imagery, motion, philosophy, audience, avoid, reason or exception. Use `--palette` per color. Attributes participate in retrieval and appear in the brief and Observatory. Inspect the full source for abbreviated guidance.

## A rehearsal in an empty, disposable instance

The sources below are synthetic. Supply `--confirm-owner` only for a judgment explicitly approved by the authorized owner.

```sh
python -m brain record specimen --kind observation --actor editor --source synthetic:frame-14 --title "Atlas sheet A" --body "A has broad margins. B has a continuous grid." --attribute medium=screenshot --attribute typography=serif --applies cover
python -m brain record cover-study --kind visual-identity --actor editor --source synthetic:frame-14 --title "Possible cover" --body "Broad margins may suit the cover." --applies cover --rel illustrates:specimen
python -m brain record atlas-cover --kind visual-identity --actor owner --source synthetic:choice-2 --title "Atlas cover" --body "Choose A over B so the title reads from a distance." --attribute spacing=wide --attribute avoid=grid --attribute exception="Index pages use a grid" --applies cover --palette '#19384E' --rel reference-for:specimen:0.9:cover --confirm-owner
python -m brain record atlas-index --kind visual-identity --actor owner --source synthetic:choice-3 --title "Atlas index" --body "Align distances in compact rows." --attribute typography="tabular figures" --applies index --confirm-owner
python -m brain context "Set the atlas title" --use-case cover
python -m brain context "Set page numbers" --use-case index
```

The observation remains immutable, the study stays hypothetical, and the confirmed identity applies only where specified. Use `--project` for project-specific choices. A context with no scope can return several styles. Ask before generalizing.

## Refine over time

```sh
python -m brain feedback cover-review --actor reviewer --source synthetic:review --origin atlas-cover --origin-revision 1 --target specimen --target-revision 1 --relation reference-for --use-case cover --outcome helpful --reason "The margin comparison answered the cover question."
python -m brain recall "Atlas" --use-case cover --trace
python -m brain check --base HEAD
```

`unhelpful` reduces propagation on this association. Feedback is bound to both revisions and that context. It cannot turn suggestions into facts. Review a changed choice separately with `update ID --revision N --attribute key=value`, attribution and explicit confirmation for confirmed content. Do not reuse stale feedback. Store a contrary choice under a distinct context if the original still applies elsewhere.

For **writing**, record `writing-style` with audience, opening, evidence, voice and examples. For **engineering** use `preference` or `decision` with constraints, alternatives and failure cases. For **sales** use approved `strategy` with audience, permitted language and excluded promises. For **operations** record a `procedure` with trigger, checks and escalation owner. Link supporting examples and keep unsupported interpretations hypothetical.
