# EduSpace

The study domain, comprising a learner's own chosen materials, the atomic
notes distilled from them, and the schedule on which those notes return. This
file is a glossary and nothing else. Every term below means exactly one thing
throughout the code, the tests and the documentation.

## The Material

**Source**:
A piece of material a learner has chosen to study, identified by a title and
either a URL or pasted text. It is the origin that every note traces back to.
_Avoid_: Document, article, material, resource

**Note**:
A single atomic claim distilled from one source, small enough to be recalled
on its own. A note that states two things is two notes.
_Avoid_: Card, flashcard, fact, snippet

**Citation**:
The exact passage of a source that produced a note. A note without one is
indistinguishable from a fabrication, so the pairing is never optional.
_Avoid_: Reference, quote, excerpt, provenance

**Corpus**:
The complete set of one learner's notes. Retrieval and the corpus map both
operate over a corpus, never over the sources directly.
_Avoid_: Library, collection, knowledge base, vault

**Corpus map**:
The two-dimensional projection of a corpus in which distance between notes
means dissimilarity of meaning.
_Avoid_: Graph, knowledge graph, visualisation, map view

## The Operations

**Distillation**:
The act of turning one source into notes carrying their citations. The term
names that step specifically, not any other use of a model.
_Avoid_: Generation, summarisation, extraction, processing

**Embedding**:
The numeric vector standing for a note's meaning, which is what makes
similarity between notes measurable.
_Avoid_: Vector, encoding, representation

**Retrieval**:
The selection of the notes in a corpus most similar to a question, which
always precedes an answer. An empty retrieval yields a refusal, never a guess.
_Avoid_: Search, lookup, query, semantic search

**Review**:
One occasion on which a note returns to the learner for recall, together with
the grade they give it. A review is what determines when that note next
appears.
_Avoid_: Repetition, drill, practice, quiz

## The People

**Learner**:
The person whose sources, notes and corpus these are. Everything in the
product belongs to exactly one learner.
_Avoid_: User, student, customer, account
