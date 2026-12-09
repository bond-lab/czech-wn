"""Tests of scripts/bcs_definitions.py."""
# ruff: noqa: I001  (release must be imported first: it finds ntumc)

import zipfile

import release  # puts ../NTUMC and scripts on the path
import bcs_definitions as b
from ntumc.wordnet.model import Entry, Sense, Synset, Text

WORD = """<html><head><style><!-- p {} --></style></head><body>
<p>Česko-anglický seznam BCS synsetů</p>
<p>1. synset ENG20-00004824-n</p><p>anglicky</p>
<p>cell:2 definice: the basic unit of all organisms příklad: cells may form colonies</p>
<p>česky</p><p>buňka:1 definice: [základní&nbsp;jednotka
 všech organismů]</p>
<p>2. synset ENG20-00009760-v anglicky move involuntarily:1 definice: move in an uncontrolled
manner česky (zareagovat:2 ) reflex:? definice: [bezděčná reakce] příklad: podmíněný r.</p>
</body></html>"""

OPEN_OFFICE = """<HTML><BODY>
<P>1. synset ENG20-00004824-n divné</P><P>anglicky</P>
<P>cell:2definice: the basic unit of all organisms</P>
<P>česky</P><P>buňka:1 definice: [nejmenší jednotka živých organismů]</P>
<P>2. synset ENG20-09290113-n divné citizen:1definice: a member of a state</P>
<P>česky</P><P>občan:1 definice: [???]</P>
</BODY></HTML>"""


def listed(**given: object) -> b.Listed:
    """An entry of part A with a definition, changed as given."""
    made = b.Listed(part="A", number=1, synset="wncze-1-n", words="buňka:1",
                    definition="základní jednotka všech organismů", lemmas={"buňka"})
    for name, value in given.items():
        setattr(made, name, value)
    return made


def synset(sid: str, definition: str | None = None, lang: str | None = None) -> Synset:
    """A synset, with a definition if one is given."""
    texts = [Text(text=definition, lang=lang)] if definition else []
    return Synset(id=sid, pos="n", definitions=texts)


def word(lemma: str, sid: str) -> Entry:
    """An entry with one sense."""
    return Entry(id=f"w-{lemma}", lemma=lemma, pos="n", senses=[Sense(id=f"s-{lemma}", synset=sid)])


def test_parse_reads_an_entry_a_paragraph_a_field():
    # Arrange
    text = b.plain(WORD)
    # Act
    found = b.parse(text, "A")
    # Assert
    first = found[0]
    assert (first.part, first.number, first.synset) == ("A", 1, "wncze-00004824-n")
    assert first.definition == "základní jednotka všech organismů"
    assert first.english.startswith("cell:2 definice: the basic unit")
    assert (first.lemmas, first.proposed, first.note) == ({"buňka"}, False, "")


def test_parse_reads_an_entry_run_together_with_proposed_words_and_an_example():
    # Arrange
    text = b.plain(WORD)
    # Act
    second = b.parse(text, "B")[1]
    # Assert
    assert second.definition == "bezděčná reakce"
    assert second.after == "příklad: podmíněný r."
    assert (second.lemmas, second.proposed) == ({"zareagovat", "reflex"}, True)


def test_parse_reads_a_note_after_the_id_and_takes_question_marks_as_no_definition():
    # Arrange
    text = b.plain(OPEN_OFFICE)
    # Act
    first, second = b.parse(text, "C2")
    # Assert
    assert (first.note, first.definition) == ("divné", "nejmenší jednotka živých organismů")
    assert first.english == "cell:2definice: the basic unit of all organisms"
    assert (second.note, second.definition, second.lemmas) == ("divné", "", {"občan"})
    assert second.english == "citizen:1definice: a member of a state"


def test_load_lets_a_later_part_replace_an_earlier(tmp_path):
    # Arrange
    path = tmp_path / "lists.zip"
    with zipfile.ZipFile(path, "w") as archive:
        for part, name in b.PARTS.items():
            page = OPEN_OFFICE if part == "C2" else WORD if part == "C1" else "<body></body>"
            archive.writestr(name, "﻿" + page)
    # Act
    found = b.load(path)
    # Assert
    assert [(e.synset, e.part) for e in found] == [
        ("wncze-00004824-n", "C2"), ("wncze-00009760-v", "C1"), ("wncze-09290113-n", "C2")]


def test_checks_name_what_a_czech_speaker_should_look_at():
    # Arrange
    plain_entry = listed()
    odd = listed(note="divné", definition="místo n. prostor", lemmas={"místo"})
    # Act
    nothing = b.checks(plain_entry, {"buňka", "cela"}, 1)
    everything = b.checks(odd, {"prostor"}, 2)
    # Assert
    assert nothing == []
    assert everything == ["noted", "words", "abbreviated", "repeated"]
    assert b.checks(listed(definition="místo děje"), {"buňka"}, 1) == ["short"]


def test_status_adds_only_where_the_synset_has_no_czech_definition():
    # Arrange
    synsets = {"wncze-1-n": synset("wncze-1-n"),
               "wncze-2-n": synset("wncze-2-n", "the basic unit", "en"),
               "wncze-3-n": synset("wncze-3-n", "nejmenší jednotka")}
    names = ("wncze-1-n", "wncze-2-n", "wncze-3-n", "wncze-4-n")
    checked = {name: (b.OK, b.OK) for name in names}
    # Act
    found = [b.status(listed(synset=s), synsets, checked) for s in names]
    # Assert
    assert found == [b.ADDED, b.ADDED, b.HAS_ONE, b.NO_SYNSET]
    assert b.status(listed(definition=""), synsets, checked) == b.NO_TEXT


def test_status_holds_the_part_that_is_a_dictionarys_text():
    # Arrange
    synsets = {"wncze-1-n": synset("wncze-1-n"),
               "wncze-3-n": synset("wncze-3-n", "nejmenší jednotka")}
    checked = {"wncze-1-n": (b.OK, b.OK), "wncze-3-n": (b.OK, b.OK)}
    # Act
    found = [b.status(listed(part="B", synset=s), synsets, checked)
             for s in ("wncze-1-n", "wncze-3-n")]
    # Assert
    assert found == [b.HELD, b.HAS_ONE]


def test_status_holds_what_either_check_did_not_accept_or_neither_saw():
    # Arrange
    synsets = {name: synset(name) for name in ("wncze-1-n", "wncze-2-n", "wncze-3-n")}
    checked = {"wncze-1-n": (b.OK, "meaning: defines the plant, not the fruit"),
               "wncze-2-n": ("language: typo", b.OK)}
    # Act
    found = [b.status(listed(synset=s), synsets, checked) for s in synsets]
    # Assert
    assert found == [b.TO_CHECK, b.TO_CHECK, b.TO_CHECK]


def test_verdicts_reads_what_the_two_checks_said(tmp_path):
    # Arrange
    path = tmp_path / "checked.tsv"
    path.write_text("synset\tcheck 1\tcheck 2\nwncze-1-n\tOK\tlanguage: typo\n",
                    encoding="utf-8")
    # Act
    found = b.verdicts(path)
    # Assert
    assert found == {"wncze-1-n": ("OK", "language: typo")}


def test_record_sets_the_definition_and_names_the_entry_as_its_source():
    # Arrange
    entry = listed(part="C2", number=2427)
    # Act
    made = b.record(entry)
    # Assert
    assert (made.action, made.synset, made.new, made.lang) == (
        "set_definition", "wncze-1-n", "základní jednotka všech organismů", None)
    assert made.source.endswith("part C no. 2427: buňka:1") and made.lexicon == release.WN_ID


def test_rows_show_both_definitions_where_the_synset_has_one_and_what_the_checks_said():
    # Arrange
    items = [synset("wncze-1-n"), synset("wncze-3-n", "nejmenší jednotka"), synset("wncze-5-n"),
             word("buňka", "wncze-1-n"), word("cela", "wncze-3-n")]
    entries = [listed(), listed(synset="wncze-3-n"), listed(synset="wncze-5-n")]
    checked = {"wncze-1-n": (b.OK, b.OK), "wncze-3-n": (b.OK, b.OK),
               "wncze-5-n": (b.OK, "meaning: too vague")}
    # Act
    sheet = b.rows(entries, items, checked)
    # Assert
    assert [r["status"] for r in sheet] == [b.ADDED, b.HAS_ONE, b.TO_CHECK]
    assert sheet[0]["check"] == "repeated" and sheet[0]["words in wordnet"] == "buňka"
    assert sheet[1]["definition in wordnet"] == "nejmenší jednotka" and sheet[1]["check 1"] == ""
    assert (sheet[2]["check 1"], sheet[2]["check 2"]) == (b.OK, "meaning: too vague")
    assert sheet[2]["check"] == "words; repeated" and set(sheet[0]) == set(b.FIELDS)
