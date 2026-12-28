# Contributing to markdown

Thanks for helping! markdown turns Markdown into HTML that is safe in a page, and into a tree to change and write back.

## Reporting a problem or an idea

Questions and open-ended ideas go to the [discussions board](https://github.com/orgs/binx-lang/discussions), shared by every BinX repository. For a bug or a concrete change, use the issue forms: they ask for what's needed to act on it (the smallest text that shows it, the HTML you expected, `binx --version`, your system). Search the issues first; it may already be there. A security problem (HTML or a link of a visitor that isn't harmless, a crash or a hang on hostile input, a limit that doesn't hold) goes to GitHub's private [Report a vulnerability](https://github.com/binx-packages/markdown/security/advisories/new) form, never a public issue.

## Pull requests

Every change comes with a test, and `./test.sh` passes: it runs the tests, every example of the CommonMark and GitHub specifications among them, and requires every line of the package to run. A change to the reader comes with a run of `interop/compare.sh`, which compares with comrak on random texts. `tables/characters.bx` is written by `tools/tables.py`: change that, not the file. Format with `binx fmt`, and say what changed in the README. A change that touches speed comes with `binx bench bench/markdown_bench.bx` numbers before and after.

For anything bigger than a fix, open an issue first. One pull request per change.

Everything else (how to behave, what makes a good change) is in the [BinX contributing guide](https://github.com/binx-lang/compiler/blob/main/CONTRIBUTING.md).

## License of contributions

This repository is licensed under the [Apache License, Version 2.0](LICENSE). By sending a pull request, you agree that your contribution is licensed the same way (section 5 of the license), including its patent grant. Only send code you wrote yourself, or code whose license allows it.
