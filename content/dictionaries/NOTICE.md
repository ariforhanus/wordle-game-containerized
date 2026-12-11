# EN/TR dictionary data notices

These notices accompany the new EN/TR answer and accepted-guess lists.
Historical .txt.backup files retain their previous provenance; this notice
covers the new derived lists and does not relicense backups or application code.

The new lists adapt ESDB/SCOWL, Wiktionary lexical data and wordfreq-based
selection. The adapted dictionary data is licensed under Creative Commons
Attribution-ShareAlike 4.0 International:
https://creativecommons.org/licenses/by-sa/4.0/
https://creativecommons.org/licenses/by-sa/4.0/legalcode
Modifications: EN/TR filtering, NFC/locale-aware casing, five-letter filtering,
deduplication, answer selection and deterministic sorting.

## Wiktionary and Kaikki.org

Credit: Wiktionary contributors; Tatu Ylonen and Wiktextract contributors for
extraction, distributed by Kaikki.org. English entries use Simple English and
Turkish editions; Turkish entries use the Turkish edition.

Original pages and contributor/edit histories:
https://simple.wiktionary.org/wiki/
https://tr.wiktionary.org/wiki/

Source download and extraction documentation:
https://kaikki.org/dictionary/rawdata.html
https://kaikki.org/trwiktionary/rawdata.html
https://github.com/tatuylonen/wiktextract

Kaikki's copyright statement offers extracted Wiktionary data under CC-BY-SA
and GFDL, as described at https://kaikki.org/dictionary/ . This adaptation uses
the CC-BY-SA route. Source rights remain applicable; no independent ownership
of upstream material is claimed. The source pages link to contributor histories.

## ESDB / SCOWL

Revision 7e99edab8e32f9f9ea2b15f249ca8d4d67237410 (2026.02.25).
https://github.com/en-wl/wordlist
Original copyright/permission notice, verbatim:

Copyright 2000-2026 by Kevin Atkinson

Permission to use, copy, modify, distribute, and sell any part of SCOWLv2, or
word lists created from it, is hereby granted without fee, provided that the
above copyright notice appears in all copies and that both the above
copyright notice and this notice appear in supporting documentation.  Kevin
Atkinson makes no representations about the suitability of this database for
any purpose.  It is provided "as is" without express or implied warranty.

SCOWL is derived from many sources, most of which are in the Public Domain.
Data from the Corpus of Contemporary American English (COCA) was also used.

All data from COCA comes from 3-gram data that is not freely available;
however, the usage is within the rights given by the NDA that was signed when
purchasing the data.  More information on COCA is available at
https://www.english-corpora.org/coca/.

The primary source of words for SCOWL comes from 12dicts and ENABLE2K.  Both
are in the Public Domain, but Alan Beale <biljir@pobox.com> deserves special
credit as he is the author of 12dicts and a major contributor to ENABLE2K.  In
addition, he gave me an incredible amount of feedback and created a number of
special lists in order to help improve the overall quality of SCOWL.

===

If you are using an official speller dictionary created by SCOWL that is not
Australian English, then no additional copyright applies and including the
notice before the === is sufficient.

If you are using the Australian English dictionary or a wordlist that uses the 'D'
SPELLING code and/or the 'AU' REGION code, the copyright after '=== AU' applies.

If you are using a generated word list larger than 80, the copyright
after '=== UKACD' applies.

If you are distributing the SCOWLv2 database or results from the SCOWL database
that is not a speller dictionary or generated word list, then both copyrights
may apply depending on the parts you use.  In addition, the WordNet copyright
MIGHT apply as WordNet was one of many sources used for the initial POS
assignment.

=== AU

The initial information for Australian English comes from Benjamin Titze:

  Copyright 2016 by Benjamin Titze

  Permission to use, copy, modify, distribute and sell this array, the
  associated software, and its documentation for any purpose is hereby
  granted without fee, provided that the above copyright notice appears
  in all copies and that both that copyright notice and this permission
  notice appear in supporting documentation. Benjamin Titze makes no
  representations about the suitability of this array for any
  purpose. It is provided "as is" without express or implied warranty.

=== UKACD

Some words used come from the UK Advanced Cryptics Dictionary:

  Copyright (c) J Ross Beresford 1993-1999. All Rights Reserved.

  The following restriction is placed on the use of this publication:
  if The UK Advanced Cryptics Dictionary is used in a software package
  or redistributed in any form, the copyright notice must be
  prominently displayed and the text of this document must be included
  verbatim.

  There are no other restrictions: I would like to see the list
  distributed as widely as possible.

=== WordNet

WordNet was used to help with the initial POS assignment:

  This software and database is being provided to you, the LICENSEE,
  by Princeton University under the following license.  By obtaining,
  using and/or copying this software and database, you agree that you
  have read, understood, and will comply with these terms and
  conditions.:

  Permission to use, copy, modify and distribute this software and
  database and its documentation for any purpose and without fee or
  royalty is hereby granted, provided that you agree to comply with
  the following copyright notice and statements, including the
  disclaimer, and that the same appear on ALL copies of the software,
  database and documentation, including modifications that you make
  for internal use or for distribution.

  WordNet 1.6 Copyright 1997 by Princeton University.  All rights
  reserved.

  THIS SOFTWARE AND DATABASE IS PROVIDED "AS IS" AND PRINCETON
  UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES, EXPRESS OR
  IMPLIED.  BY WAY OF EXAMPLE, BUT NOT LIMITATION, PRINCETON
  UNIVERSITY MAKES NO REPRESENTATIONS OR WARRANTIES OF MERCHANT-
  ABILITY OR FITNESS FOR ANY PARTICULAR PURPOSE OR THAT THE USE OF THE
  LICENSED SOFTWARE, DATABASE OR DOCUMENTATION WILL NOT INFRINGE ANY
  THIRD PARTY PATENTS, COPYRIGHTS, TRADEMARKS OR OTHER RIGHTS.

  The name of Princeton University or Princeton may not be used in
  advertising or publicity pertaining to distribution of the software
  and/or database.  Title to copyright in this software, database and
  any associated documentation shall at all times remain with
  Princeton University and LICENSEE agrees to preserve same.


## wordfreq

Version 3.1.1; credit Robyn Speer and the SUBTLEX authors Marc Brysbaert et al.
SUBTLEX is freely available data. https://github.com/rspeer/wordfreq
Used offline to select common answers; the running application does not require
wordfreq. The following attribution text was retrieved from upstream NOTICE.md:
https://github.com/rspeer/wordfreq/blob/master/NOTICE.md

wordfreq  
Copyright 2022 Robyn Speer

# Attribution notes

Robyn Speer must be credited as Robyn Speer, which is her maiden name, used on academic work.
Crediting her as Elia Robyn Lake (her married name) will make the credit less effective, as it will
not line up with other work.

Crediting Robyn Speer by a different name than one of the above is a serious violation of the license,
in which case you do not have permission to use, copy, or redistribute wordfreq.

If you use wordfreq in academic work, you must cite it. See "Citing wordfreq" in README.md.

# Included licenses

`wordfreq` is freely redistributable under the Apache license (see
`LICENSE.txt`), and it includes data files that may be
redistributed under a Creative Commons Attribution-ShareAlike 4.0
license (<https://creativecommons.org/licenses/by-sa/4.0/>).

`wordfreq` contains data extracted from Google Books Ngrams
(<http://books.google.com/ngrams>) and Google Books Syntactic Ngrams
(<http://commondatastorage.googleapis.com/books/syntactic-ngrams/index.html>).
The terms of use of this data are:

    Ngram Viewer graphs and data may be freely used for any purpose, although
    acknowledgement of Google Books Ngram Viewer as the source, and inclusion
    of a link to http://books.google.com/ngrams, would be appreciated.

`wordfreq` also contains data derived from the following Creative Commons-licensed
sources:

- The Leeds Internet Corpus, from the University of Leeds Centre for Translation
  Studies (<http://corpus.leeds.ac.uk/list.html>)

- Wikipedia, the free encyclopedia (<http://www.wikipedia.org>)

- ParaCrawl, a multilingual Web crawl (<https://paracrawl.eu>)

It contains data from OPUS OpenSubtitles 2018
(<http://opus.nlpl.eu/OpenSubtitles.php>), whose data originates from the
OpenSubtitles project (<http://www.opensubtitles.org/>) and may be used with
attribution to OpenSubtitles.

It contains data from various SUBTLEX word lists: SUBTLEX-US, SUBTLEX-UK,
SUBTLEX-CH, SUBTLEX-DE, and SUBTLEX-NL, created by Marc Brysbaert et al.
(see citations below) and available at
<http://crr.ugent.be/programs-data/subtitle-frequencies>.

I (Robyn Speer) have obtained permission by e-mail from Marc Brysbaert to
distribute these wordlists in wordfreq, to be used for any purpose, not just
for academic use, under these conditions:

- Wordfreq and code derived from it must credit the SUBTLEX authors.
- It must remain clear that SUBTLEX is freely available data.

These terms are similar to the Creative Commons Attribution-ShareAlike license.

Some additional data was collected by a custom application that watched the
streaming Twitter API, in accordance with Twitter's Developer Agreement &
Policy. This software gives statistics about words that were commonly used on
Twitter; it does not display or republish any Twitter content, and does not
contain any content from after Twitter's sale.


