# Changelog

The major changes in each release.  Every change since 2.1 is a record
in `changes/`; see `changes/README.md` for the details.

## 2.3 (not yet released)

### Added

* English definitions, from Princeton WordNet 2.0, for 75 synsets that
  have no ILI and had no definition.
* A Czech definition, and an example from the NTU-MC corpus, for *moci*
  'can' (`ntumc02041`).
* 70 senses that the NTU-MC corpus is tagged with, each with the note
  "to check" until a Czech speaker has looked at it: 67 that annotators
  added and that were held, and 3 from the NTU-MC's copy of the Czech
  wordnet.  31 synsets, 9 examples and 1 definition come with them.
* 4,745 Czech definitions for base-concept synsets, written by students
  at Masaryk University in 2006-2008 (the wordnet had 970).  764 more
  wait for a Czech speaker to check them.

### Fixed

* Six synsets get the ILI of their Princeton 3.0 concept.
* *metér* is a word for the typesetter (i89135, with *sazeč* and
  *typograf*), not a concept of its own.
* *jev* 'phenomenon' and *proces* 'process' are no longer each other's
  hypernym: *jev* is a kind of *proces*, as in Princeton WordNet 3.0.

### Changed

* Pronouns and other pro-forms are kept in omw-pronoun's Czech lexicon,
  `omw-pronoun-cs`.  `wncze` has all its words (11 senses, 8 case forms
  and 45 English definitions are new); `wncze-min` leaves them out and
  requires it.  *kde* and *kam* are two concepts now, and with *kdy*
  and *tady* they are adpositions; *proč* is an adverb; *oni* is
  `pronoun:3;Pl`.
* A release is not made if a synset is its own hypernym.
* Two lexicons are released: `wncze`, with the English definitions and
  the relations that omw-ntumc gives the 128 concepts shared with other
  NTU-MC wordnets, and `wncze-min` without them, for Cygnet.

## 2.2 (2026-11-15)

34,662 words, 48,302 senses, 28,977 synsets.

### Added

* 813 senses, 82 examples and 4 definitions added to Czech in the
  NTU-MC wordnet (2024-2025), most by students at Palacký University
  tagging Karel Čapek's *Válka s mloky*, with 508 new synsets for them.
* 578 relations from Princeton WordNet 3.0, between new synsets and
  the rest and between synsets of 2.1 that lacked them.
* 1,245 examples for 795 verb synsets, from the examples in their verb
  frames.
* Counts for 1,736 senses: how often each is tagged in the NTU-MC Czech
  corpus.

### Fixed

* No ILI is on two synsets: 69 were, through the source's map from
  Princeton WordNet 2.0.  18 synsets get the right ILI, 50 lose a wrong
  one, and the two synsets for *kalhoty* are merged.
* A word is in a synset once: three were there twice.
* Four synsets have the part of speech of their concept; the source
  had another.
* Lemmas are words: a sense number, punctuation or a second word in
  the lemma is gone (13 lemmas); a note in brackets (*zmar (plánů)*,
  *medicína (hovor.)*) is now a note on the sense (64); and a
  description listed as a word is now the definition of its synset
  (15).

### Changed

* A verb frame that names verbs of its synset is on those verbs only,
  not on every verb of the synset (887 senses).
* The lexicon is now the last release and an ordered log of changes
  (`release.py`), not a conversion of the DEBVisDic source.
* A release must pass the validation of the `wn` module.

## 2.1 (2026-11-14)

34,089 words, 47,506 senses, 28,470 synsets.

* The first release in WN-LMF: the latest version of the Czech WordNet
  in DEBVisDic (`wncze21.xml`), converted without loss
  (`scripts/visdic2lmf.py`), under CC BY-SA 4.0.
* The three source versions are released with it.
