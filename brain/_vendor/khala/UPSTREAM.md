# Khala attribution

The Khala source here comes from Andy Hu and the Khala contributors, at revision `d7563aaf841534af8556ee33ce8e6878f2186741`. The Apache 2.0 license is included in this directory. The vendored `store.py`, `rules.py`, `clock.py` and `LICENSE` are byte-for-byte copies. The empty package markers and BRAIN adapter are local additions. [Pinned Khala source](https://github.com/shuiandy/khala/tree/d7563aaf841534af8556ee33ce8e6878f2186741)

| Path | SHA-256 |
| --- | --- |
| `store.py` | `62fb0e4775b7062ede969e4a841e11692d94854f44a1b099e464ef1d350e64e3` |
| `rules.py` | `279c29dd030607a81409d410c9719eafa29f20f286c3234fab955542225fa863` |
| `clock.py` | `d400ceb888bf2e8ef3796d9ddba7a6be37375d8ff52e68217cc845b327bb1403` |
| `LICENSE` | `cfc7749b96f63bd31c3c42b5c471bf756814053e847c10f3eb003417bc523d30` |

BRAIN calls Khala's snapshot reader, frontmatter checks and Git tree/ref operations. Khala's server, authentication database, web application, hooks and inbox are outside this import. For an upstream update, compare the new revision to these files, review changes to the used Git methods and rerun the BRAIN transaction, restore and transport tests before replacing the pin.
