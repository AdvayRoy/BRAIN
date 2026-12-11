# Crossgrain connectome

A cue can recover evidence the caller never named. In the fictional exhibit, **Pier nine** matches a series of observations. The series points to a rule, which points to a recording procedure. The procedure has zero lexical overlap with that cue. An agent can still retrieve it, inspect the route, apply the rule and leave a new finding for another agent. The original evidence survives subsequent review.

The **symbolic layer** consists of typed records, claims, provenance, task state, relation constraints and review rules. **Associative retrieval** uses deterministic weighted graph propagation. **Learned mode** adds a small trained neural network to the ranking. These mechanisms model aspects of memory computationally. Biological fidelity, subjective understanding and a learned model of the owner remain untested.

The historical experiment below uses the original isolated harbor and studio repositories. Current checkout commands read the single [engineering and creative domain](../knowledge/README.md).

## What persists

| Authority | State | Recovery |
| --- | --- | --- |
| Accepted Git history per scope | Markdown records, forward links, task revisions, attributed experiences, decisions, proposals, feedback and idempotency receipts | Restore or fetch the accepted head and verify history |
| Versioned runtime | Policy, gates, inference code, dependency pins and the fictional training set | Check out the matching code and install the pins |
| Authorized host | Credentials, grants and private checkout access | Provision separately, with no credentials in a scope history |
| Rebuildable state | TF-IDF vocabulary, adjacency, reverse links, task bindings, activations, model parameters, rankings and Observatory | Recompute from eligible snapshots, request, UTC day and code |

The GitHub design treats accepted private main as canonical. The tested topology uses two independent local worker processes and a local bare acceptance repository. Only full-scope trusted workers may receive raw history. [Replica protocol and limitations](operations.md)

```mermaid
flowchart LR
  Q[Task and scope grants] --> S[Pin each authorized head]
  S --> C[Lexical, palette and project cues]
  S --> G[Typed links and review events]
  C --> P[Personalized PageRank]
  G --> P
  P --> N[Optional trained region reranker]
  P --> W[Bounded working memory]
  N --> W
  W --> A[Agent executes under host policy]
  A --> E[Attributed evidence and handoff]
  E --> H[Accepted scope history]
  H --> S
  E --> R[Review a proposed lesson]
  R --> H
```

## From task to activation

1. **Authorize first.** Resolve every requested scope against the authenticated principal before loading any snapshot. Deduplicate scope requests and pin a commit per scope. An explicit project restricts project-specific candidates to that project. General records can still contribute. Proposals never enter retrieval. Reviewer feedback supplies numeric modulation only. Its prose stays outside both term statistics and the node set.
2. **Encode the stimulus.** Fit L2-normalized word TF-IDF on eligible titles, bodies, applicable uses, current project state and structured claims. The dot product with the query is cosine similarity. Ordinary `search` retains the prototype's strict all-token search. The stronger `lexical` comparison uses this same TF-IDF without gates or propagation. [scikit-learn TF-IDF](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfVectorizer.html)
3. **Gate the cue.** Multiply by the product of applicable record factors. A focused region gets 1.6, an exact use-case match 1.8 and an explicit mismatch zero. Add 0.14 for exact applicability, 0.16 for the named project and any matching visual signal, also multiplied by the gate. Normalize the cue vector to unit mass. An empty vector produces an abstention. A project or use case alone can supply context and is flagged when there is no matching lexical or visual cue.
4. **Reconstruct the graph.** Each record supplies a directed list of up to twelve links. Missing optional weights on older records default to 1. An edge's effective strength is the product of its stored weight, relation coefficient, revision-specific feedback multiplier and destination gate. An incompatible edge context or closed endpoint removes the route. Normalize outgoing strengths at each node. For `documents`, `follows` and `supports`, derive a reverse edge at 0.45 times the forward base strength, using the new destination's gate. This lets a project retrieve newly captured episodes. A named project can also activate matching owner-confirmed style records in an explicitly authorized second scope. Those computed links exist only for that request.
5. **Propagate.** Let `s` be the seed distribution, `P` the row-normalized transition matrix and `d = 0.68`. Dangling rows redistribute to `s`. The solver finds `a = (1 − d)s + d Pᵀa`. Crossgrain calls igraph's directed, weighted personalized PageRank with PRPACK. Each active edge carries stationary flow `d × a[source] × P[source,target]`. The diagnostic replay independently computes six updates from the seed, then displays the solver's stationary answer. The sixth update can differ from that answer. Tests verify mass and stationary balance including dangling redistribution. [igraph API](https://igraph.org/python/versions/latest/api/igraph.Graph.html)
6. **Explain and bound.** Use igraph shortest paths on negative log probabilities from a virtual source to identify a most probable individual route. The stationary score aggregates all walks, including cycles. Return up to twelve compact records with source, revision, evidence status, lexical similarity, gates and route. Report retained mass, hypotheses, staleness and relevant conflicting structured claims. A score expresses share of activation. It gives no probability that a statement is true. Conflict detection covers explicit keys and values, so a contradiction expressed only in prose can escape it.

Relation coefficients are engineering priors. Dependencies and guidance use 1.0, support 0.9, references 0.85, motivation 0.8, illustration 0.75, sequence 0.65 and project documentation 0.55. Only relative strengths matter within a row. Increasing the weight of the sole outgoing edge leaves its normalized probability at one. [Executable retrieval rules](../brain/cognition.py)

## Nine functional regions

The regions participate in routing and score aggregation. They share a retrieval engine. Each record currently has one primary region.

| Region | Computation | Synthetic example |
| --- | --- | --- |
| Visual | Match supplied RGB palettes by symmetric average nearest-color distance. Exact matches take precedence in the visual seed. A matching use case can bind the project to a reference. | Ink, orange and cream return the dock identity |
| Creative taste | Gate explicit preferences by medium and propagate from examples to compositional choices | A failed fogged-glass proof reaches the single-shape preference |
| Language and writing | Route approved writing records by audience and output type | Visitor text and technical reporting activate different voices |
| Engineering | Follow requirements, procedures and hypotheses. Speculation receives a 0.35 factor. | The series leads to a 350 ms decision and procedure |
| Experience | Score findings, handoffs and observations by age. Follow continuity and project backlinks. | A worker recovers the preceding measurement |
| Strategy | Connect sequencing policies and approved lessons to their grounds and dependencies | A second room depends on a rehearsal check |
| Ambition | Connect stated goals to strategies via motivation links | Independent navigation motivates a staged rollout |
| Project | Bind a named project to its evidence and matching references. Blocked stages get 1.4. | A failed acceptance gate changes the active project state |
| Executive | Prioritize blocked, open and done tasks by factors 1.6, 1.25 and 0.15 | The replay check closes while a booking remains blocked |

Visual similarity uses explicit hex colors, with `exp(−(D(A,B)+D(B,A))/100)` above 0.4, where each D averages nearest-neighbor distances in byte RGB. This is a simple descriptor of color. Image semantics, composition analysis and voice generation require additional models and evidence. The fixtures express the taste and goals of a fictional subject.

## Plasticity, consolidation and time

A reviewer records a helpful or unhelpful event for a particular forward relation, both record revisions and an exact use case. The net vote count is clipped to ±3. The multiplier is `2^(clipped votes / 2)`. A countervailing vote can undo a previous judgment. An endpoint revision retires the old modulation. The effect is deterministic and observable in the trace. Feedback never changes eligibility, claims or truth labels. Read frequency and silence carry no feedback.

Experience has a 45-day half-life above a 0.25 floor. At 90 days the multiplier is 0.4375. A record past its review interval gets a separate 0.5 factor. Retrieval computes these factors using UTC calendar days. Raw evidence survives aging. A historical trace can be rebuilt by selecting the recorded commit map and scoring day. Project state retains its own `state_basis` when an agent advances an owner-defined project.

A contributor requests consolidation of a structured project key. The runtime checks all active and evidentiary values for disagreement, requires at least two distinct reporting principals and selects up to ten attributed witnesses. It proposes a deterministic statement with links to immutable findings. On approval it checks for new contradictions, changed witnesses and duplicate lessons before atomically publishing the review and a semantic record. A rejected or conflicting candidate cannot change memory through this path. Agreement about one shared synthetic series demonstrates reproducibility of the calculation. Independent real-world corroboration would require distinct verified sources. [Review code](../brain/service.py) · [Operation examples](contract.md)

## What is trained

The opt-in `learned` path fits a multilabel scikit-learn MLP on 32 synthetic task-to-useful-region judgments. Inputs are character 3–4-gram TF-IDF. A 16-unit tanh layer feeds nine region outputs. L-BFGS optimizes the weights with L2 regularization and a fixed seed. A record's stationary mass is multiplied by `0.5 + region output`, then renormalized. Zero-mass candidates stay at zero. Training happens locally on first use and caches only the fitted objects in process. The inputs contain no owner data, record IDs or evaluation relevance lists. The output is an experimental utility signal with no probability calibration. [Training code](../brain/learning.py) · [Synthetic judgments](../fixtures/region-feedback.json) · [MLPClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html)

A next experiment would predict **relative edge utility** from paired helpful and unhelpful choices, using relation type, cue similarity, target region, age and task context. Keep judgments bound to the visible candidate set and revisions. Fit per permitted domain, split by project and time, and keep a frozen direct-lookup set. Evaluate against both the gate-only and PageRank baselines, then test shuffled labels and removed links. Limit learned gains, allow abstention, and retain an exact deterministic fallback. Automatic personal calibration requires separately authorized evidence and review.

## Retrieval experiment

**Hypothesis.** Propagation will recover related records with little lexical overlap. It can also divert mass away from a literal match. Adding a small neural reranker may help only when useful region supervision generalizes.

**Data and execution.** Twenty authored queries use the same 23 eligible records across the fictional harbor and studio scopes. Six cases each exercise direct lookup, associative recall and context selection. Two additional out-of-vocabulary cases have empty relevance lists. The synthetic training examples and evaluation cases use distinct prompts but share a domain and author. The labels were authored alongside the fixture. The regression set deliberately includes useful links, so performance on independent projects remains unknown. Every method uses the same scope boundaries and top-three budget. The contextual methods receive the supplied use-case label. The gate-only ablation isolates its contribution. [Tasks and relevance judgments](../fixtures/retrieval.json) · [Harness](../brain/benchmark.py)

| Method | Recall@3 | MRR@3 | nDCG@3 | Direct recall | Associative recall | Contextual recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Existing all-token search | .333 | .333 | .333 | 1.000 | .000 | .000 |
| TF-IDF cosine | .648 | .880 | .689 | 1.000 | .444 | .500 |
| Context gates, no walk | .741 | .972 | .780 | 1.000 | .444 | .778 |
| **Personalized PageRank** | **.852** | .944 | **.879** | .833 | .833 | .889 |
| PageRank + neural reranking | .833 | .944 | .866 | .833 | .833 | .833 |

Macro recall averages the fraction of relevant items found per positive task. MRR uses the reciprocal rank of the first relevant result within three, with zero on a miss. Binary nDCG discounts later hits relative to ideal order. All five systems abstained on both negative controls. Each authenticated search used unchanged Git heads during the benchmark. The two controls cover missing vocabulary only.

**Interpretation.** Graph propagation gained 11.1 percentage points of Recall@3 over the gated ablation. Gated cues won on first-hit rank. On the direct query *paper log*, the completed archive task lost mass to the paper-proof branch. TF-IDF ranked the archived task first. This failure accounts for the direct-query regression. The learned model also lost ground overall. The default stays deterministic. The sample supports a targeted test of associative recall and gives no estimate of personal usefulness, false-memory risk on natural inputs, or performance at scale.

## Git experiment and measured feedback

| Snapshot in the original local verification run | Event |
| --- | --- |
| `50fb2131b2` | Initial fixture with five observations and the decision |
| `e48bee0559` | Agent A used recall, computed median 250 ms and maximum 360 ms, then saved evidence and a handoff |
| `3e0536de6d` | A new Agent B replica began at A's exact head, checked the handoff, independently found one event above 350 ms, marked the project blocked and proposed consolidation |
| `85c4ed01fe` | The reviewer approved a lesson citing both findings |
| `dff9dbbbc0` | A reviewer marked the link from observations to the acceptance rule helpful for engineering handoffs |

The last two snapshots use the same task and evidence. The effective transition probability rose from **0.6422 to 0.7173** and the rule's stationary activation rose from **13.18% to 13.94%**. Retrying the same event kept the same commit. A third clean replica reconstructed the final one-scope result. The two agents were independent deterministic Python workers. The authority accepted trusted local Git histories using fast-forward checks. The code also tests rejection of divergent history.

## Observatory and reconstruction

Run the optional experiment in the [README](../README.md) and open `.brain/experiment/observatory.html`. The page embeds six measured stimuli and five time slices. The region layout is fixed. Node radius, region percentages, edge intensity and arrows derive from the measured trace. The sidebar holds the final working set during playback. Selecting any node reveals source, revision, gate factors and available outgoing paths. The learned view draws the deterministic graph and separately reports the reranked context.

Run `python -m brain.replay .brain/experiment` from the installed runtime to restore both generated bundles into temporary Git stores, check their integrity, verify reachability and recompute all eleven traces and rankings using the stored requests and scoring dates. Exact equality is checked with the pinned numerical stack. Object IDs vary on a fresh experiment because Git and provenance retain real timestamps. Machine-readable results are written to `.brain/experiment/results.json`.

An eventual live Observatory would compare two selected commit maps, distinguish topology changes from cue and rank changes, show each contributor's source lineage and support counterfactual removal of an edge or exclusion of a source. It should reconstruct on the authorized host with role-filtered queries, hold reviewer decisions behind distinct credentials and record accepted corrections as new Git events. Start performance work with snapshot-keyed sparse indexes and incremental record diffs. Current activation scans and vectorizes the authorized corpus per request. The prototype limits full diagnostic output to 256 eligible nodes.

## Research and implementation choices

| Reference | Mechanism examined | Decision in Crossgrain |
| --- | --- | --- |
| [HippoRAG](https://arxiv.org/abs/2405.14831) | Query cues, relational indexing and personalized PageRank | Use weighted walks over explicit records with traceable IDs. The prototype uses authored relationships and deterministic links from mutations. |
| [HippoRAG 2](https://arxiv.org/abs/2502.14802) · [pinned search code](https://github.com/OSU-NLP-Group/HippoRAG/blob/d5c8329422e0a0b834a15874545cb6a74b4f9b26/src/hipporag/HippoRAG.py#L2008-L2216) | Fact and passage seeds, recognition and PRPACK on an undirected projection | Reuse igraph's solver. Keep direct record cues, directional edges and task-specific strength. Dense encoding, OpenIE and LLM filtering remain external experiments. |
| [A-MEM](https://arxiv.org/abs/2502.12110) · [pinned memory system](https://github.com/agiresearch/A-mem/blob/ceffb860f0712bbae97b184d440df62bc910ca8d/agentic_memory/memory_system.py#L590-L668) | Addition of a note can trigger neighbor retrieval and model-proposed link or context changes | Capture attributed events, compute backlinks on read and route semantic changes through a reproducible proposal. No model receives the corpus to rewrite its neighbors. |
| [Soar episodic memory](https://soar.eecs.umich.edu/soar_manual/07_EpisodicMemory/) · [semantic memory](https://soar.eecs.umich.edu/soar_manual/06_SemanticMemory/) | Separate experience traces, reusable knowledge and working memory | Distinguish witnessed episodes, reviewed lessons and the transient ranked set. The external agent owns planning and action. |
| [Working memory activation](https://www.cmu.edu/dietrich/psychology/memorylab/publications/96_jra_lmr_cl.pdf) · [Soar architecture](https://soar.eecs.umich.edu/soar_manual/02_TheSoarArchitecture/) | Limited working context and cue-dependent retrieval | Bound the result and expose competing signals. The numerical priors are engineering choices without human-memory calibration. |
| [Hopfield 1982](https://www.dna.caltech.edu/courses/cs191/paperscs191/Hopfield82.pdf) · [modern Hopfield networks](https://arxiv.org/abs/2008.02217) | Partial cues retrieve patterns through attractor or energy-based dynamics | Test recovery from incomplete cues. Crossgrain solves a stochastic walk and trains a separate feedforward network. A recurrent attractor model would require its own capacity and interference tests. |

Upstream code was inspected at the linked revisions. Crossgrain runs the pinned Khala storage subset, igraph, NumPy and scikit-learn locally. The published research systems' benchmark results are independent of every number above.
