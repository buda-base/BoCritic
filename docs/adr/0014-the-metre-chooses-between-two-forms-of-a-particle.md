# The metre chooses between two forms of a particle

Extends ADR 0006.

After a vowel some particles have two correct forms: written onto the syllable (པའི, པས, པའང) or as a syllable of their own (པ་ཡི, པ་ཡིས, པ་ཡང). They mean the same. BoOrtho's particle rules accept both, and a language model hesitates. In verse, though, only one of them gives the line its length.

So a new rule, `metre`, is tried after the particle rule. It chooses a reading when

- the location is in a line of verse: the two lines before and the two after call for one length;
- the readings differ in nothing but the form of such a particle;
- exactly one of the two forms gives the line that length.

The location is tagged `rule/fits_the_metre`, and its note says how many syllables the line should have. Like every rule it outranks support (ADR 0006), and it only chooses a reading some witness has (ADR 0004).

**For any other difference the metre is shown and does not choose.** Each reading has `metre_off`, how many syllables the line lacks with it (below 0: how many it has too many). A reading that breaks the metre is suspect, but the line may be short because of something else in it.

**Lines of the critical text that break the metre are listed** in `CriticalEdition.metre_breaks`, whether or not the witnesses differ there. An editor can look for a lost syllable in them.

What a line is, how its syllables are counted (པའོ is one or two, པདྨ is two) and when a shorter line is a refrain is BoOrtho's to say: `verse_lines` and `verse_length`. The line is the base witness's; where the base has another mistake in the same line, no form may fit, and the location is weighed as before.

## What we know

In BoCorpus, the form in the text is the one that fits the metre 97.7% to 99.8% of the time, depending on the particle (BoOrtho, `docs/corpus.md`). In a test on held-out texts, the metre was right for 96% to 98% of these particles, KenLM for 90% to 93%.

On the three demos it changes little:

| | tilo-naro | zla-od-gzhon-nu | zab-mo-nang-don |
| --- | ---: | ---: | ---: |
| variant locations in verse | 5 of 661 | 51 of 312 | 1,287 of 3,165 |
| settled by the metre | 1 | 0 | 1 |
| weighed, and the readings differ in length | 0 | 0 | 39 |
| of these, the proposal fits the metre | | | 39 |
| lines listed in `metre_breaks` | 0 | 1 | 2 |

Both locations it settles go to the reading most witnesses have anyway. The witnesses of these texts are close to one another; the rule should matter more where a text was copied by ear. That is still to be seen.
