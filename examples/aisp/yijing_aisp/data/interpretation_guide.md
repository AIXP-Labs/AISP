# Reading a six-line cast

The first line drawn is the bottom line. Read the six values in draw order. For the primary key, write 0 for 6 or 8 and 1 for 7 or 9. For the changed key, flip only positions drawn as 6 or 9. Number changing lines from 1 at the bottom. Without a change, report one figure.

The first three digits form the lower trigram. The table lists the upper trigram first. For example, 7, 7, 9, 8, 8, 8 gives 111000 (11, Tai). Line 3 changes, producing 110000 (19, Lin). Reject a cast with a missing line or an unexpected value. If a key is missing from the table, report the lines and the lookup limitation. Never guess a name.

## Interpreting a result

1. Start with the number, name and two trigrams. Use the six-bit key to distinguish names with similar pronunciations.
2. Relate the keyword to the question. Treat changing lines as prompts to consider what might change. The table contains no individual line commentary.
3. Give one practical reflection and close with the exact statement below. The assertion at `interpret.step4` checks the field. Check the last delivered line separately.

For reflection only, not deterministic prediction.

## Sources and scope

The sequence and traditional names come from the ancient Zhou Yi. The lower and upper trigram pairs were checked against the [Zhou Yi table](https://zh.wikisource.org/wiki/周易) and the [list of hexagrams](https://en.wikipedia.org/wiki/List_of_hexagrams_of_the_I_Ching). The order also corresponds to the [Unicode Yijing block](https://www.unicode.org/charts/PDF/U4DC0.pdf) starting at U+4DC0. Number 32 uses 恒, also written 恆.

These teaching notes do not reproduce a modern translation or a chart. The English labels are brief glosses. The keywords are prompts for reflection, not predictions or quotations.
