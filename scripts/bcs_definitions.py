#!/usr/bin/env python3
"""Czech definitions for the base-concept synsets, from the Masaryk lists.

    uv run scripts/bcs_definitions.py            # say what would be added, write the sheet
    uv run scripts/bcs_definitions.py --write    # and add the records to the log

``sources/wnczdef.zip`` holds four lists, *Česko-anglický seznam BCS
synsetů* (NLPlab FI MU Brno, 2006-2008).  An entry is::

    7. synset ENG20-00004824-n
    anglicky
    cell:2 definice: (biology) the basic structural ... příklad: ...
    česky
    buňka:1 definice: [(z biologie) základní strukturální ...]

The Czech definition is the text in square brackets.  ``wndefC2`` is a
later version of the end of part C and replaces those entries of
``wndefC1``; some of its entries have a note after the synset id
(*divné* 'odd').  In the Czech words a word in brackets, or with ``:?``
for its sense number, is a change someone proposed.

For each synset of the wordnet that has no Czech definition this makes
a ``set_definition`` record.  A synset that has one is left alone.
Running it again adds nothing.

Parts A and C were written by students at Masaryk University and have
the licence of the wordnet.  Part B is held (``HELD_PARTS``): most of
its definitions are those of *Slovník spisovného jazyka českého*, which
is not ours to release.

A definition of parts A and C is added only if both of two checks
accepted it (``changes/bcs-definitions-checked.tsv``: the synset and
each check's verdict, ``OK`` or what is wrong).  The checks were made
by a language model, which may hold a definition back but adds nothing:
what either check did not accept waits for a Czech speaker.

The sheet (``changes/bcs-definitions.tsv``) has a line for every entry:
what was done, and in ``check`` what a Czech speaker should look at
(``CHECKS``).
"""

from __future__ import annotations

import argparse
import csv
import html
import logging
import re
import sys
import zipfile
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT.parent / "NTUMC"))

from ntumc.wordnet import changes, lmf  # noqa: E402
from ntumc.wordnet.changes import Change  # noqa: E402
from ntumc.wordnet.model import Entry, Item, Synset  # noqa: E402

import release  # noqa: E402

SOURCE_ZIP = ROOT / "sources" / "wnczdef.zip"
SHEET = ROOT / "changes" / "bcs-definitions.tsv"
CHECKED = ROOT / "changes" / "bcs-definitions-checked.tsv"
PARTS = {"A": "wndefA-filled.html", "B": "wndefB-filled.html",
         "C1": "wndefC1-filled.html", "C2": "wndefC2-filled.html"}  # a later part replaces
DATE = "2026-12-09"
USER = "fcbond"
SOURCE = ("Česko-anglický seznam BCS synsetů (NLPlab FI MU Brno, 2006-2008; "
          "sources/wnczdef.zip), part {part} no. {number}: {words}")
REASON = "the synset had no Czech definition; the list has one written for it"

HELD_PARTS = {"B"}  # definitions taken from a dictionary

ADDED = "added"
HELD = "held: the text of a dictionary"
TO_CHECK = "held: for a Czech speaker to check"
OK = "OK"
HAS_ONE = "has a definition"
NO_TEXT = "no definition in the list"
NO_SYNSET = "not in the wordnet"

CHECKS = {
    "noted": "the list has a note on the synset",
    "words": "the list and the synset share no word",
    "abbreviated": "has the abbreviations of a dictionary",
    "short": "one or two words",
    "repeated": "the same text is on another synset",
}

HEAD = re.compile(r"(\d+)\. synset (ENG20-\d{8}-[nvab])")
NOTE = re.compile(r"^(?:–\s*)?(?:hodně\s+)?divné(?:\s*\([^)]*\))?|^!+")
SENSE = re.compile(r":\s*[\d?]+|[,()]")  # what stands between two words of an entry
ABBREVIATION = re.compile(
    r"(?<!\w)(?:n|něj|kt|ap|zprav|zvl|zejm|popř|urč|růz|někt|nejč|pův|náb|obyč|dř|zř|řidč|obv"
    r"|význ|veř|kniž|expr|zast|ob|hovor|hl|přen|jm)\.")
FIELDS = ["synset", "part", "no", "status", "check 1", "check 2", "check", "note",
          "words proposed", "words in list", "words in wordnet", "english", "definition",
          "definition in wordnet"]

Verdicts = dict[str, tuple[str, str]]  # synset -> what each of the two checks said

log = logging.getLogger("bcs_definitions")


@dataclass(slots=True)
class Listed:
    """An entry of a list.

    Attributes:
        part: the list it is in (``A``, ``B``, ``C1``, ``C2``)
        number: its number in that list
        synset: the synset here, e.g. ``wncze-00004824-n``
        note: what is written after the synset id, e.g. ``divné``
        english: the English words, definition and examples
        words: the Czech words as written, with sense numbers
        definition: the Czech definition, without its brackets
        after: what follows the definition, e.g. an example
    """

    part: str
    number: int
    synset: str
    note: str = ""
    english: str = ""
    words: str = ""
    definition: str = ""
    after: str = ""
    lemmas: set[str] = field(default_factory=set)
    proposed: bool = False


def plain(page: str) -> str:
    """The text of an HTML page, on one line.

    Args:
        page: a page saved by Word or OpenOffice

    Returns:
        The text of its body, with single spaces
    """
    body = page[re.search(r"<body", page, flags=re.I).start():]
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return " ".join(html.unescape(re.sub(r"<[^>]+>", " ", body)).split())


def lemmas(words: str) -> set[str]:
    """The Czech words of an entry, without sense numbers and brackets."""
    return {w for w in (piece.strip(" ?") for piece in SENSE.split(words)) if w}


def entry(part: str, number: int, synset: str, body: str) -> Listed:
    """One entry from the text that follows its heading.

    Args:
        part: the list
        number: the number in the heading
        synset: the ``ENG20-`` id in the heading
        body: the text up to the next heading

    Returns:
        The entry; ``definition`` is empty if none could be read
    """
    out = Listed(part=part, number=number, synset=f"{release.WN_ID}-{synset[len('ENG20-'):]}")
    english, _, czech = body.partition("česky")
    english = english.strip()
    note = NOTE.match(english)
    if note:
        out.note, english = note.group(0), english[note.end():]
    out.english = english.strip().removeprefix("anglicky").strip()
    out.words, rest = (re.split(r"de ?finice:", czech, maxsplit=1) + [""])[:2]
    out.words = out.words.strip()
    out.lemmas = lemmas(out.words)
    out.proposed = "?" in out.words or "(" in out.words
    found = re.search(r"\[(.*?)\](.*)$", rest)
    if found:
        text = " ".join(found.group(1).split())
        out.definition = text if re.search(r"\w", text) else ""
        out.after = found.group(2).strip()
    return out


def parse(text: str, part: str) -> list[Listed]:
    """The entries of one list.

    Args:
        text: the text of the list, on one line
        part: the list's name

    Returns:
        Its entries, in order
    """
    heads = list(HEAD.finditer(text))
    ends = [h.start() for h in heads][1:] + [len(text)]
    return [entry(part, int(h.group(1)), h.group(2), text[h.end():end])
            for h, end in zip(heads, ends, strict=False)]


def load(path: Path) -> list[Listed]:
    """The entries of the lists in the archive, a later part replacing an earlier.

    Args:
        path: ``sources/wnczdef.zip``

    Returns:
        One entry for each synset, in the order of the lists
    """
    found: dict[str, Listed] = {}
    with zipfile.ZipFile(path) as archive:
        for part, name in PARTS.items():
            page = archive.read(name).decode("utf-8-sig")
            for e in parse(plain(page), part):
                found[e.synset] = e
    return list(found.values())


def checks(e: Listed, have: set[str], repeats: int) -> list[str]:
    """What a Czech speaker should look at in an entry's definition.

    Args:
        e: the entry
        have: the words of the synset in the wordnet
        repeats: how many entries have this definition

    Returns:
        Keys of ``CHECKS``
    """
    out = []
    if e.note:
        out.append("noted")
    if not e.lemmas & have:
        out.append("words")
    if ABBREVIATION.search(e.definition):
        out.append("abbreviated")
    if len(e.definition.split()) <= 2:
        out.append("short")
    if repeats > 1:
        out.append("repeated")
    return out


def verdicts(path: Path) -> Verdicts:
    """What the two checks said of each definition.

    Args:
        path: a tab-separated file with ``synset``, ``check 1`` and ``check 2``

    Returns:
        synset -> the two verdicts, each ``OK`` or what is wrong
    """
    with path.open(encoding="utf-8", newline="") as f:
        return {r["synset"]: (r["check 1"], r["check 2"])
                for r in csv.DictReader(f, delimiter="\t")}


def status(e: Listed, synsets: dict[str, Synset], checked: Verdicts) -> str:
    """What is done with an entry: ``ADDED`` or why not.

    Args:
        e: the entry
        synsets: the synsets of the wordnet, without the definitions this script added
        checked: what the two checks said

    Returns:
        ``ADDED`` if the synset has no Czech definition, the part is not held
        and both checks accepted the definition; otherwise why it is not added
    """
    synset = synsets.get(e.synset)
    if synset is None:
        return NO_SYNSET
    if any(not d.lang for d in synset.definitions):
        return HAS_ONE
    if not e.definition:
        return NO_TEXT
    if e.part[0] in HELD_PARTS:
        return HELD
    return ADDED if checked.get(e.synset) == (OK, OK) else TO_CHECK


def record(e: Listed) -> Change:
    """The ``set_definition`` record for an entry, without id."""
    return Change(action="set_definition", lexicon=release.WN_ID, synset=e.synset,
                  new=e.definition, user=USER, date=DATE, reason=REASON,
                  source=SOURCE.format(part=e.part[0], number=e.number, words=e.words))


def rows(listed: list[Listed], items: list[Item], checked: Verdicts) -> list[dict[str, str]]:
    """The lines of the sheet.

    Args:
        listed: the entries
        items: the wordnet, without the definitions this script added
        checked: what the two checks said

    Returns:
        One line for each entry, with ``FIELDS``
    """
    synsets = {str(i.id): i for i in items if isinstance(i, Synset)}
    words: dict[str, set[str]] = {}
    for i in items:
        if isinstance(i, Entry):
            for s in i.senses:
                words.setdefault(str(s.synset), set()).add(str(i.lemma))
    repeats = Counter(e.definition for e in listed
                      if e.definition and e.part[0] not in HELD_PARTS)
    out = []
    for e in listed:
        what = status(e, synsets, checked)
        said = checked.get(e.synset, ("", "")) if what in (ADDED, TO_CHECK) else ("", "")
        have = words.get(e.synset, set())
        own = [str(d.text) for d in synsets[e.synset].definitions if not d.lang] \
            if what == HAS_ONE else []
        check = checks(e, have, repeats[e.definition]) if what in (ADDED, TO_CHECK) else []
        out.append({"synset": e.synset, "part": e.part, "no": str(e.number), "status": what,
                    "check 1": said[0], "check 2": said[1],
                    "check": "; ".join(check), "note": e.note,
                    "words proposed": "yes" if e.proposed else "", "words in list": e.words,
                    "words in wordnet": ", ".join(sorted(have)), "english": e.english,
                    "definition": e.definition, "definition in wordnet": " | ".join(own)})
    return out


def main() -> None:
    """Entry point."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true",
                        help="add the records to the change log")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    release.fetch_base()
    log_records = list(changes.read(release.CHANGES))
    ours = {c.synset for c in log_records
            if c.action == "set_definition" and (c.source or "").startswith(SOURCE[:30])}
    before = [c for c in log_records if c.synset not in ours or c.action != "set_definition"]
    items, conflicts = changes.apply(list(lmf.read(release.BASE)), before)
    if conflicts:
        for line in conflicts:
            log.error(line)
        sys.exit(1)
    listed = load(SOURCE_ZIP)
    sheet = rows(listed, items, verdicts(CHECKED))
    with SHEET.open("w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, FIELDS, delimiter="\t", lineterminator="\n")
        out.writeheader()
        out.writerows(sheet)
    for what, n in sorted(Counter(r["status"] for r in sheet).items()):
        log.info("%5d %s", n, what)
    for key, n in sorted(Counter(k for r in sheet for k in r["check"].split("; ") if k).items()):
        log.info("%5d %s: %s", n, key, CHECKS[key])
    new = [record(e) for e, r in zip(listed, sheet, strict=True)
           if r["status"] == ADDED and e.synset not in ours]
    log.info("%d new records", len(new))
    stale = ours - {r["synset"] for r in sheet if r["status"] == ADDED}
    if stale:
        log.error("%d definitions in the log are not to be added: take their records out",
                  len(stale))
        sys.exit(1)
    if not args.write:
        return
    base = f"{release.WN_ID}-{release.BASE_VERSION}"
    last = max(int(str(c.id).rsplit("-", 1)[1]) for c in log_records)
    with release.CHANGES.open("a", encoding="utf-8") as f:
        for n, c in enumerate(new, last + 1):
            c.id, c.base = f"{base}-{n}", base
            f.write(changes.dumps(c) + "\n")
    log.info("Added %d records to %s", len(new), release.CHANGES)


if __name__ == "__main__":
    main()
