# Optional acquisition from committed Python

Crossgrain retains its existing recall engine. The adapter uses [Graphify's pinned extractor](https://github.com/Graphify-Labs/graphify/blob/27692ddcecec0e183315329e8f418a7c1ff62244/graphify/extract.py) for tree-sitter parsing and cross-file call resolution. Inspect a small authorized slice of one local Git checkout. The command reports static candidates. Check them manually against the code before proposing a record.

Install the add-on only where needed. It brings additional upstream grammars and libraries. The core works without it. Use an approved package index or offline wheelhouse.

```sh
python -m pip install --only-binary=:all: -r requirements-graphify.txt
python -m brain analyze ../source --project coast --source atlas --file gate.py --file ledger.py
```

Replace the checkout, active project ID, non-sensitive source label and exact file paths. The default report is read-only. With explicit write authority, repeat with `--draft module-paths --actor analyst` on a task branch. The result is **one** attributed finding linked to the project, with source revision and up to six module pairs with line numbers. Record architectural rationale separately after review. Rerun after a source change with the same file selection, a fresh draft ID and `--follows module-paths`. Check revision and current evidence. Old findings remain searchable.

## Scope and limits

- Reads 2–32 explicitly selected regular UTF-8 Python blobs at local HEAD, up to 256 KiB each. Uncommitted edits, submodules, symlinks and arbitrary paths are excluded. It rejects common sensitive filenames and credential patterns. A caller still must authorize and inspect each file. Source paths and SHAs themselves may be sensitive.
- The isolated Python worker gets a temporary input tree, cache, home and minimal environment. The target is never imported. There is no model, URL ingestion, shell execution of source, repository checkout or persistent symbol index. Use trusted source and a restricted offline environment for sensitive inputs. Python isolation is not a security sandbox. Native parsers can fail. Temporary files may survive abrupt termination.
- Keep only parser-reported EXTRACTED cross-file calls, one witness per directed pair. Dynamic dispatch, wrappers, aliases and incomplete selections may mislead. No path proves runtime behavior. A missing path cannot establish absence.
- The [wider upstream system](https://github.com/Graphify-Labs/graphify/tree/27692ddcecec0e183315329e8f418a7c1ff62244) also provides graph traversal, community detection, caching, document ingestion and agent skills. Full rebuilds on bounded slices avoid cross-project cache retention. Existing typed links and PageRank already serve retrieval. Community reports, document and model ingestion, broad indexing and global hooks stay outside this workflow.

## What the trial measured

In the distribution with the add-on, run `python -m tools.graphify_trial`. The synthetic five-file fixture produced 10 nodes, 14 edges and three cross-module calls. In one local run analysis took 0.56 seconds inside the Python process. The raw graph JSON measured 5,151 bytes including temporary path metadata. The proposed Markdown finding was 812 bytes. With Harborlight as the starting corpus, three fixed questions went from 0/3 to 3/3 containing the expected call in the top three and the brief. Briefs went from 3,229–3,240 to 3,264–3,321 UTF-8 bytes. The test also changes one call, rebuilds and verifies the previous finding stays intact.

This measures acquisition of missing facts on a small, constructed example. It does not compare model accuracy or prove superiority to a carefully written note. Runtime and byte counts vary by machine, path and snapshot.

## Attribution

Pinned `graphifyy==0.9.130`, `tree-sitter==0.25.2` and `tree-sitter-python==0.25.0`. The installed extractor matched the cited upstream file byte-for-byte. Packages are optional external dependencies. Their implementations are not redistributed. Preserve [Graphify NOTICE](licenses/graphify/NOTICE), [Apache 2.0](licenses/graphify/LICENSE), [earlier MIT terms](licenses/graphify/LICENSE-MIT), [tree-sitter binding MIT](licenses/graphify/tree_sitter-LICENSE) and [Python grammar MIT](licenses/graphify/tree_sitter_python-LICENSE). Review the resolved transitive packages for your own environment before redistribution.
