# Sources

The files as we received them.  Nothing here is edited, except where
noted.

## Czech WordNet (CC BY-SA 4.0)

From the Natural Language Processing Centre, Faculty of Informatics,
Masaryk University (<https://deb.fi.muni.cz/>), sent by Adam Rambousek
on 2026-11-05, who wrote: "Feel free to combine and extend any data as
you see fit. As for the license, consider all three files as released
under CC BY-SA."  All three are DEBVisDic XML and come from the same
base; each adds different synsets.

| file | from | sha256 |
|---|---|---|
| `wncze21.xml.zip` | <https://deb.fi.muni.cz/dl/wncze21.xml.zip> | `ed96ff10a46600614f5e8f7e681fc5021e0445cbc2023b9c38f3fa505b89cff1` |
| `wncze-blahus.xml.zip` | <https://deb.fi.muni.cz/dl/wncze-blahus.xml.zip> | `7d6959315cf0775f11c327ab3a472768d6469e70c2e9e653848086b3ee255df9` |
| `wncze-ext.xml.zip` | <https://deb.fi.muni.cz/dl/wncze-ext.xml.zip> | `1c5b66926f467cd0c8e02843c966e59ff9ad69b54777d70483913d85a4b94c33` |

* `wncze21.xml.zip`: the latest version in DEBVisDic, 28,468 synsets.
  Release 2.1 is made from it.
* `wncze-blahus.xml.zip`: 40,919 synsets.  Extended automatically by
  Marek Blahuš (diploma thesis, 2011, <https://is.muni.cz/th/ukl2c/>):
  the English words of Princeton WordNet synsets were translated with
  Josef Fronek's *Velký anglicko-český slovník* (LEDA, 2006) and
  confident matches were added.  It is built on a version with
  derivational relations (`derived`, `eng_derivative`; Pala and
  Hlaváčková 2007, <https://aclanthology.org/W07-1710/>).  **Not
  checked by hand**: a check of 600 synsets found that 30% had wrong or
  unwanted synonyms and 20% of the new synsets had the wrong hypernym;
  the version was not to be published before thorough editing, though
  it is available for research (Rambousek, Horák and Pala 2018, p. 3,
  <https://doi.org/10.11649/cs.1715>).
* `wncze-ext.xml.zip`: 28,667 synsets.  Extended a little in a
  linguistics thesis at the University of Naples (200 new synsets, with
  definitions and examples).

The verb frames (`VALENCY`) are described in `notes/verb-frames.md`.
They were written for the Czech WordNet in the BalkaNet project; the
VerbaLex valency lexicon (<http://hdl.handle.net/11234/1-2824>) was
later built from them and other lexicons.

## Czech definitions for the base concepts (CC BY-SA 4.0, but for part B)

`wnczdef.zip` holds four lists titled *Česko-anglický seznam BCS
synsetů* ('Czech-English list of BCS synsets', NLPlab FI MU Brno), from
the Natural Language Processing Centre, Masaryk University, sent by
Adam Rambousek in December 2026.  For each base-concept synset of the Czech WordNet a
list gives the Princeton WordNet 2.0 words, definition and examples,
and the Czech words with a Czech definition in square brackets.

| file in the archive | synsets | made with |
|---|---|---|
| `wndefA-filled.html` | 2,837 | Microsoft Word, 2006 |
| `wndefB-filled.html` | 2,840 | Microsoft Word, 2006 |
| `wndefC1-filled.html` | 2,839 | Microsoft Word, 2006 |
| `wndefC2-filled.html` | 424 | OpenOffice.org, last changed 2008 |

`wndefC2-filled.html` is a later version of nos. 2416-2839 of part C:
it fills definitions that `wndefC1-filled.html` leaves as `[???]` and
has notes on some synsets (*divné* 'odd').  The parts do not overlap:
8,516 synsets in all.

The definitions of parts A and C were written by students at Masaryk
University, for the most part as translations of the Princeton
definition, and have the licence of the wordnet (CC BY-SA 4.0).
Rambousek, Pala and Tukačová (2017, section 2.5,
<https://ceur-ws.org/Vol-1899/CfWNs_2017_proc3-paper_9.pdf>) describe
them: "students of the linguistics course at the Faculty of Arts were
asked to update the missing parts.  Czech definitions were written for
5,676 synsets from the Base Concepts set, consulting both Princeton
Wordnet definitions and Czech explanatory dictionaries.  These
revisions are currently only saved in text files and were not inserted
into Czech Wordnet."  Parts A and C have 5,676 synsets.

**Part B is not used.**  Its definitions are dictionary definitions of
a Czech word, most of them from *Slovník spisovného jazyka českého*
(SSJČ, © Ústav pro jazyk český; <https://ssjc.ujc.cas.cz/>), with its
abbreviations (*n.*, *něj.*, *kt.*, *ap.*).  Of 20 taken at random and
compared with the dictionary on 2026-12-09, 8 are a sense of SSJČ word
for word, 8 are one with a few words dropped or changed (one of these
is from *Slovník spisovné češtiny*), 2 begin with one and end
otherwise, and 2 are not in either (one is in *Akademický slovník
cizích slov*).  That text is not ours to release, and it defines the
word rather than the synset.

`scripts/bcs_definitions.py` reads the archive.

sha256 `e45c55274c0f9ca8fadb5f50b46a82b189c672992594251fb296ec1d3517df3a`

## PDT annotation dictionary (a different licence)

`nas_anotacni_slovnik.xml` is **not** covered by the CC BY-SA licence
of this repository.  It is the version of the Czech WordNet used to
annotate the Prague Dependency Treebank (Hajič et al. 2004,
<https://ufal.mff.cuni.cz/~pecina/files/lrec-2004.pdf>), from
<https://lindat.mff.cuni.cz/repository/handle/11858/00-097C-0000-0001-487A-4>.
Its licence is CC BY-NC-SA 3.0 (non-commercial); see the record for
the terms.

It is an older VisDic XML (23,094 synsets, ISO-8859-2, with the sense
number in a `SENSE` element and the relation type in a `TYPE` element).
One change was made to the file: `<wn>` and `</wn>` were added around
the synsets so that it parses.  It is kept for reference and is not
part of any release; `scripts/visdic2lmf.py` does not read it.

sha256 `7b507541928215e783d9d7cc402ae52ead0838372becf69c4ffa1ae645ea88dd`
