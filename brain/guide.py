"""Small, reversible onboarding steps. Nothing here accesses a remote or another instance."""

from argparse import Namespace
from pathlib import Path

from .instance import DOMAINS, PRESETS, PRIMARY, initialize, read_config, validate_config, write_config


def ask(label, default=""):
    suffix = f" [{default}]" if default else ""
    return input(label + suffix + " › ").strip() or default


def choose(label, choices, default):
    print("   " + " · ".join(PRIMARY if choices is PRESETS else choices))
    while (answer := ask(label, default).lower()) not in choices:
        print("Pick one of the listed choices.")
    return answer


def setup(root, directory=None):
    """Review the complete proposed profile before writing any files."""
    if directory and not (root / "distribution.sha256").is_file():
        raise ValueError("Use start from the distribution, or configure to change this instance.")
    current = None if directory else read_config(root)
    if not directory and not current:
        raise ValueError("Start your own instance first with start ../my-vault.")
    print("Crossgrain   /   Your vault\nEnter keeps the default. Skip anything private. Ctrl-C cancels.")
    print("Anyone with repository access can read its history. No remote will be created.")
    name = ask("What shall we call it?", current.name if current else "My vault")
    edition = choose("Which edition fits?", PRESETS, current.edition if current else "builder")
    domains = current.domains if current and current.edition == edition else PRESETS[edition]
    if edition in {"commercial", "enterprise"}:
        print(
            "Use an organization-owned private repo per audience. Start with an approved product, brand or operating rule."
        )
    elif edition == "personal":
        print("Start with a preference, writing style or routine. Keep different audiences separate.")
    else:
        print("Start with one project decision, design principle or engineering practice.")
    print("Available areas   " + "  ".join(DOMAINS))
    selection = ask("Choose areas separated by spaces, or '-' for none", " ".join(domains))
    fields = {
        "name": name,
        "edition": edition,
        "domains": [] if selection == "-" else selection.replace(",", " ").split(),
    }
    for key, prompt in [
        ("owner", "Who is this for?"),
        ("purpose", "What should it help with?"),
        ("guidance", "How should agents work here?"),
    ]:
        value = ask(prompt + "  (optional, '-' clears)", (getattr(current, key) if current else None) or "")
        fields[key] = value if value and value != "-" else None
    first = None
    if not current:
        first = ask("One practice you want remembered?  (optional)")
        if first:
            why = ask("Why, and when does it apply?  (optional)")
            first += "\n\n" + why if why else ""
    from .instance import Instance, safe_text

    proposal = validate_config(Instance.model_validate((current.model_dump() if current else {}) | fields))
    safe_text(first or "")
    print(proposal.model_dump_json(indent=2, exclude_none=True))
    if first:
        print("First practice · owner-confirmed by local-owner\n" + first)
    if (
        ask("Save this local profile" + (" and confirm this practice" if first else "") + "? [y/N]").lower()
        != "y"
    ):
        return "Cancelled. No changes."
    if current:
        if read_config(root) != current:
            raise ValueError("Profile changed during setup. Reopen configure.")
        write_config(root, proposal)
        return "Updated brain.json. Review the diff before sharing."
    result = initialize(root, Namespace(directory=directory, example=False), config=proposal, first=first)
    from .__main__ import parser
    from .checkout import run

    instruction = (
        "\nNext, from "
        + result["directory"]
        + " run python -m brain check. For a task brief use python -m brain context 'your task'."
    )
    if first:
        brief = run(Path(result["directory"]), parser().parse_args(["context", "First practice"]))
        return brief + instruction
    return "Created your empty vault." + instruction + " Add a first choice with python -m brain teach."


def teach(root):
    from .__main__ import parser
    from .checkout import read_notes, run

    if not read_config(root):
        raise ValueError("Use teach in your independent instance.")
    print("Crossgrain   /   Teach a preference\nOnly cite references that may be shared in this vault.")
    print("Nothing is downloaded. For a screenshot, describe what you can observe.")
    kind = choose(
        "What are you recording?",
        ["visual-identity", "writing-style", "preference", "observation", "reference", "decision"],
        "preference",
    )
    slug = ask("Short ID, e.g. field-guide")
    title = ask("Title")
    body = ask("What did you notice or choose?")
    if not body:
        raise ValueError("An observation or choice is required.")
    for label, prompt in [
        ("Alternative", "What did you reject or compare it with?"),
        ("Reason", "Why?"),
        ("Scope", "Where does this apply, and where does it stop?"),
    ]:
        answer = ask(prompt + "  (optional)")
        if answer:
            body += "\n\n" + label + " — " + answer
    source = ask("Source, e.g. a permitted URL, sample ID or review reference")
    actor = ask("Your actor ID")
    argv = [
        "record",
        slug,
        "--title",
        title,
        "--kind",
        kind,
        "--body",
        body,
        "--actor",
        actor,
        "--source",
        source,
    ]
    notes = read_notes(root)
    projects = [r.ref.id for r in notes.values() if r.kind == "project" and r.lifecycle == "active"]
    if projects:
        project = choose("Attach to a project?", ["none", *projects], "none")
        if project != "none":
            argv += ["--project", project]
    for flag, label in [("--applies", "Context IDs"), ("--rel", "Related record IDs")] + (
        [("--palette", "Hex colours, e.g. #F25118")] if kind in {"visual-identity", "reference"} else []
    ):
        for value in ask(label + "  (space separated, optional)").split():
            argv += [flag, ("reference-for:" if flag == "--rel" else "") + value]
    if (
        kind != "observation"
        and ask("Does the cited source explicitly confirm the owner's choice? [y/N]").lower() == "y"
    ):
        argv += ["--confirm-owner"]
    args = parser().parse_args(argv)
    from .checkout import SCOPE, validate_links
    from .repository import encode
    from .vault import make_record

    note = make_record(args, SCOPE)
    validate_links(note, notes)
    proposed = encode(note, None)
    from .instance import safe_text

    safe_text(proposed)
    print(proposed)
    if ask("Write this draft for review? [y/N]").lower() == "y":
        return run(root, args)
    return "Cancelled. No changes."
