#!/usr/bin/env python3
"""Random Markdown: python3 make_texts.py <seed> <how many> <words> <file> [kind]

The marks of Markdown one after the other in no order at all, which is where
two readers disagree if they ever do. A line of `␞` stands between two texts.
"""
import random
import sys

ALL = [
    "*", "**", "_", "__", "***", "[", "]", "(", ")", "<", ">", "`", "``", "!", '"', "'", "\\", "&", "&amp;",
    ":", "|", "-", "~~", "=", "+", "^", ".", "a", "b", "é", "word", " ", "  ", "\n", "\n", "\n\n", "\t", "> ",
    "- ", "* ", "+ ", "1. ", "2) ", "# ", "## ", "```\n", "~~~\n", "---\n", "===\n", "    ", "<b>", "</b>",
    "<div>", "<!--", "-->", "[a]", "[a]: /u\n", "[a](/u)", "![x](y)", "<http://a.b>", "http://a.bc",
    "www.a.bc", "|a|b|\n", "|-|-|\n", "- [x] ", "&#42;", "”", "*a", "a*", "_a", "a_", '("t")', "1", "0",
]
KINDS = {
    "marks": ["*", "**", "_", "__", "***", "a", " ", "b", "é", "(", ".", "[", "](/u)", "`"],
    "lists": [
        "- ", "* ", "1. ", "10) ", "  ", "    ", "\t", "> ", "a", "\n", "\n", "\n\n", "# ", "```\n",
        "[a]: /u\n", "---\n", "<div>\n", "   ", " ",
    ],
    "links": [
        "[", "]", "(", ")", "<", ">", "/u", '"t"', "'t'", "(t)", "\\", " ", "\n", "[a]", "a", "![", "&lt;",
        "[a]: b\n", ":", "`", "*", "é", "ẞ", "[ẞ]",
    ],
    "html": [
        "<", "a", "/", ">", " ", "\n", "=", '"', "'", "b", "<!--", "--", "-->", "<?", "?>", "<!", "<![CDATA[",
        "]]>", "<div", "<pre>", "</pre>", "x", "<script>", "</script>", "\n\n", "`",
    ],
}

seed, count, words, path = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
parts = KINDS[sys.argv[5]] if len(sys.argv) > 5 else ALL
dice = random.Random(seed)
texts = ["".join(dice.choice(parts) for _ in range(dice.randint(1, words))) + "\n" for _ in range(count)]
open(path, "w").write("␞\n".join(texts))
