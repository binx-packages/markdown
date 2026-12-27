# markdown

Markdown for [BinX](https://binx-lang.org): text into HTML that is safe in a page, or into a tree you can look through, change and write back.

```binx
import http
import markdown

fn show(req: http.Request) -> http.Response {
  let comment = "Le **meilleur** latte de [Montréal](https://montreal.ca) <script>alert(1)</script>"
  http.html(markdown.html(comment))
}
```

```html
<p>Le <strong>meilleur</strong> latte de <a href="https://montreal.ca">Montréal</a> &lt;script&gt;alert(1)&lt;/script&gt;</p>
```

- **Safe from the start.** A visitor's HTML comes out as text, and a `javascript:` link leads nowhere. Text goes through as HTML only when the program wrote it, and the compiler checks that.
- **The whole of CommonMark and of GitHub's Markdown.** All 652 examples of the CommonMark 0.31.2 specification and all 672 of GitHub's give exactly the HTML they should.
- **More to write with, each behind a setting.** Footnotes, heading ids, a table of contents, alerts, definitions, front matter, attributes, formulas, emoji names, smart quotes and others.
- **A tree.** Change the links, collect the images, color the code with a function of yours, or format a file.
- **Hostile text takes linear time.** Twice the text takes about twice the time, and there are limits on size, nesting and growth.
- **It asks for nothing.** No other package, and no permission for the network, files or the environment.

## Installing

```sh
binx add github.com/binx-packages/markdown
```

## Contents

- [Text into HTML](#text-into-html)
- [A text of your own](#a-text-of-your-own)
- [Settings](#settings)
- [What the settings add](#what-the-settings-add)
- [Words, and an excerpt](#words-and-an-excerpt)
- [The tree](#the-tree)
- [Changing a document](#changing-a-document)
- [A renderer of your own](#a-renderer-of-your-own)
- [A table of contents](#a-table-of-contents)
- [Front matter](#front-matter)
- [Formatting a file](#formatting-a-file)
- [Hostile text](#hostile-text)
- [Compared with Go and Rust](#compared-with-go-and-rust)
- [Speed](#speed)
- [Limits](#limits)
- [Tests](#tests)
- [License](#license)

## Text into HTML

| Function | Gives |
|---|---|
| `markdown.html(text)` | The text as HTML |
| `markdown.inline(text)` | One line of it, without the `<p>` around: for a title or a button |
| `markdown.trusted_html(text)` | The HTML of [a text of your own](#a-text-of-your-own) |
| `markdown.text(text)` | The [words](#words-and-an-excerpt), without marks |
| `markdown.excerpt(text, max)` | The first words, `max` characters at most |
| `markdown.format(text)` | The text [written again](#formatting-a-file), the same way everywhere |
| `markdown.parse(text)` | [The tree](#the-tree) |
| `markdown.escape(text)` | The text with its marks escaped, to put a visitor's words in Markdown of yours |

If you know Laravel, `markdown.html(text)` is `Str::markdown($text)`, and `markdown.inline(text)` is `Str::inlineMarkdown($text)`.

```binx
markdown.inline("Ouvert **aujourd'hui**")               // Ouvert <strong>aujourd'hui</strong>

let name = "*Ana*"
markdown.html("Bonjour **{markdown.escape(name)}** !")  // <p>Bonjour <strong>*Ana*</strong> !</p>
```

These functions know CommonMark and what GitHub adds to it: tables, task lists, `~~strikethrough~~` and addresses by themselves.

## A text of your own

In BinX, HTML is [marked in the types](https://github.com/binx-lang/compiler/blob/main/docs/attributes.md). `http.html` takes only HTML that is known to be safe, and `markdown.html` gives that. So the first example compiles, and a page made of the visitor's own text doesn't.

A text that the program wrote may hold HTML. It stays as it is:

```binx
markdown.trusted_html("Appuyez sur <kbd>Entrée</kbd>")   // <p>Appuyez sur <kbd>Entrée</kbd></p>
```

A text from a file or a visitor is refused there, when the program compiles. For a file you wrote yourself, say so with a function of yours:

```binx
// The pages of docs/ are ours.
@trusted(html)
fn our_page(name: String) -> String! {
  fs.read("docs/" + name)
}

markdown.trusted_html(our_page("menu.md"))
```

`markdown.Options(filter_tags: true)` still takes out nine tags GitHub never lets through, such as `<script>` and `<iframe>`, even from a trusted text.

## Settings

`markdown.Options(...)` has the same functions as methods. Name only what you change:

```binx
let set = markdown.Options(footnotes: true, heading_ids: true, hard_breaks: true)
set.html(text)
```

| Ready-made | What is on |
|---|---|
| `markdown.Options()` | CommonMark, tables, task lists, strikethrough, addresses: what `markdown.html` uses |
| `markdown.commonmark()` | CommonMark and nothing else |
| `markdown.github()` | GitHub: also footnotes, alerts, emoji names, formulas and heading ids |
| `markdown.everything()` | Everything in the next section |

### What people can write

| Setting | Default | Turns on |
|---|---|---|
| `tables` | `true` | <code>&#124; a &#124; b &#124;</code> with a line of `---` under it |
| `strikethrough` | `true` | `~~old~~` |
| `tasks` | `true` | `- [ ] to do`, `- [x] done` |
| `autolinks` | `true` | `www.montreal.ca`, `https://montreal.ca` and `info@example.com` become links |
| `footnotes` | `false` | `text[^1]`, then `[^1]: the note` |
| `heading_ids` | `false` | `# Les prix` gets `id="les-prix"`, the way GitHub does it |
| `anchors` | `false` | A link to itself in each heading that has an id |
| `toc_marker` | `""` | The paragraph that becomes the table of contents, like `"[TOC]"` |
| `definitions` | `false` | `Latte`, then `: with milk` on the next line |
| `alerts` | `false` | `> [!NOTE]`, also `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`; a title may follow |
| `smart` | `false` | Curly quotes, `--` and `---` as dashes, `...` as one character |
| `front_matter` | `false` | The lines between two `---` or `+++` at the top [go apart](#front-matter) |
| `attributes` | `false` | `# Prix {#prix .big}` and `[a](b){.button title="Go"}` |
| `math` | `false` | `$x^2$` and `$$x^2$$`, left as text for a library in the page |
| `emoji` | `false` | `:coffee:`, with GitHub's 1,913 names |
| `superscript`, `subscript` | `false` | `x^2^`, `H~2~O` |
| `highlight`, `insert` | `false` | `==marked==`, `++added++` |
| `underline` | `false` | `__text__` is underlined and not bold |
| `spoilers` | `false` | <code>&#124;&#124;hidden&#124;&#124;</code>, in a `<span class="spoiler">` |
| `wikilinks` | `false` | `[[page]]` and <code>[[page&#124;words]]</code> |
| `references` | `{}` | Addresses by name for every text: `{"menu": "/menu"}` makes `[menu]` a link |

### What a visitor's text may do

| Setting | Default | |
|---|---|---|
| `raw_html` | `markdown.Escape` | HTML comes out as text; `markdown.Remove` leaves the tags out |
| `filter_tags` | `false` | GitHub's list of nine tags, taken out of a trusted text too |
| `schemes` | `http`, `https`, `mailto`, `tel`, `sms`, `ftp`, `ftps`, `sftp`, `xmpp`, `irc`, `ircs`, `geo` | What a link may start with. `/menu` and `#prix` are always fine. `["*"]` lets everything through |
| `image_schemes` | `http`, `https` | The same for images |
| `allowed_attributes` | `title`, `width`, `height`, `lang`, `dir`, `align`, `loading` | What `{name=value}` may set, besides `data-...` and `aria-...` |

A link that isn't allowed keeps its words and loses its address: `<a>words</a>`.

### How the HTML looks

| Setting | Default | |
|---|---|---|
| `hard_breaks` | `false` | Every line break is a `<br />` |
| `soft_break` | `"\n"` | What a line break is otherwise |
| `xhtml` | `true` | `<br />`, as the specifications write it; `false` writes `<br>` |
| `nested_bold` | `true` | Bold inside bold gives two tags; GitHub gives one |
| `code_class` | `"language-"` | Goes before a code block's language in its class |
| `id_prefix` | `""` | Goes before every id, so that a visitor's heading can't take the name of a part of your page |
| `link_rel` | `""` | The `rel` of links, like `"nofollow"` |
| `away_rel`, `away_target` | `""` | The `rel` and `target` of links to other sites; without an `away_rel`, they get `link_rel` |
| `anchor_text` | `"#"` | The words of the link that `anchors` adds |
| `back_text`, `back_label` | `"↩"`, `"Back to reference"` | The link from a footnote to its place |
| `quotes` | `["“", "”", "‘", "’"]` | The quotes that `smart` writes: `["« ", " »", "‹", "›"]` for French |
| `alert_titles` | `{"note": "Note", ...}` | The title of each kind of alert |
| `excerpt_end` | `"..."` | What stands where an excerpt was cut |
| `toc_from`, `toc_to` | `1`, `6` | The levels in the table of contents |
| `table_width` | `60` | `format` lines a table's columns up unless they're wider than this |

### Limits you can set

| Setting | Default | |
|---|---|---|
| `max_size` | `100_000_000` | Bytes of text. A longer one isn't read: it comes out as it is, in a `<pre>` |
| `max_nesting` | `100` | Blocks inside blocks. What goes deeper is text |
| `max_parentheses` | `32` | Parentheses inside a link's address |
| `max_cells` | `500_000` | Empty cells added to a table's short rows |
| `max_growth` | `100_000` | Bytes that links by name (`[menu]`) may add beyond the text's own size |

## What the settings add

`markdown.everything()` reads all of this:

```markdown
# Le menu {#menu .big}

Un café[^1] :coffee: coûte $5 + t$.

> [!TIP] Bon à savoir
> Le lait d'avoine est ==gratuit==.

Latte
: Du café et du lait
: Le plus vendu

[^1]: Torréfié à Montréal.
```

and gives:

```html
<h1 id="menu" class="big">Le menu</h1>
<p>Un café<sup class="footnote-ref"><a href="#fn-1" id="fnref-1" data-footnote-ref>1</a></sup> ☕ coûte <span class="math math-inline">5 + t</span>.</p>
<div class="markdown-alert markdown-alert-tip">
<p class="markdown-alert-title">Bon à savoir</p>
<p>Le lait d’avoine est <mark>gratuit</mark>.</p>
</div>
<dl>
<dt>Latte</dt>
<dd>Du café et du lait</dd>
<dd>Le plus vendu</dd>
</dl>
<section class="footnotes" data-footnotes>
<ol>
<li id="fn-1">
<p>Torréfié à Montréal. <a href="#fnref-1" class="footnote-backref" data-footnote-backref data-footnote-backref-idx="1" aria-label="Back to reference 1">↩</a></p>
</li>
</ol>
</section>
```

The names of the classes are GitHub's, so its style sheets fit. Formulas come out as text in a `math math-inline` or `math math-display` element, where KaTeX or MathJax can find them.

## Words, and an excerpt

```binx
let text = "# Le café\n\nOuvert **sept** jours, de [7 h](/heures) à 18 h."

markdown.text(text)          // Le café
                             // Ouvert sept jours, de 7 h à 18 h.
markdown.excerpt(text, 20)   // Ouvert sept jours,...
```

`text` is for a search index or a mail without HTML: a line for each block, a tab between a table's cells, and an image's description in its place. `excerpt` takes the words of the paragraphs, without the headings, and cuts between two words. Both give plain text: in a page, put it through `http.escape`.

## The tree

`markdown.parse(text)` gives a `markdown.Document`:

| Method | Gives |
|---|---|
| `html()`, `text()`, `excerpt(max)` | As above |
| `markdown()` | The document written as [Markdown](#formatting-a-file) |
| `root()` | The `Page` node, with everything in it |
| `nodes(kind)` | Every node of a kind, in the order of the text |
| `links()`, `images()` | `nodes(markdown.Link)` and `nodes(markdown.Image)` |
| `headings()` | Each heading's `level`, `id` and `text` |
| `toc()` | The [table of contents](#a-table-of-contents) |
| `front_matter`, `front_matter_kind` | See [front matter](#front-matter) |

```binx
let doc = markdown.parse("![Un latte](latte.jpg) et [le menu](/menu)")

for image in doc.images() {
  print("{image.url}: {image.plain()}")   // latte.jpg: Un latte
}
```

A `markdown.Node` has these fields. Each kind uses the ones that make sense for it:

| Field | For | |
|---|---|---|
| `kind` | all | What it is: see the list below |
| `children` | most | The nodes inside |
| `text` | `Text`, `Code`, `CodeBlock`, `Math`, `MathBlock`, `HtmlTag`, `HtmlBlock`, `Alert`, `Footnote`, `FootnoteRef` | Its text; an alert's kind (`note`); a footnote's name |
| `url`, `title` | `Link`, `Image` | `title` is also an `Alert`'s |
| `level` | `Heading` | 1 to 6 |
| `language` | `CodeBlock` | All that stands after the three backquotes |
| `start` | `NumberedList` | Its first number |
| `loose` | lists, `Meaning` | Its items are paragraphs |
| `checked` | `Item` | A `Bool?`: `none` without a box |
| `align`, `header` | `Cell`, `Row` | `left`, `center`, `right`, or nothing |
| `wide` | `Math` | Written between two `$$` |
| `id`, `classes`, `attributes` | `Heading`, `Link`, `Image` | A `String`, a `List[String]`, a `Map[String, String]` |
| `line` | blocks | Where it starts in the text, from 1 |

`node.plain()` gives a node's words without marks.

The kinds of blocks: `Page`, `Paragraph`, `Heading`, `Quote`, `Alert`, `BulletList`, `NumberedList`, `Item`, `CodeBlock`, `HtmlBlock`, `MathBlock`, `Divider`, `Table`, `Row`, `Cell`, `Definitions`, `Term`, `Meaning`, `Footnote`.

And in a sentence: `Text`, `Bold`, `Italic`, `Strike`, `Superscript`, `Subscript`, `Highlight`, `Inserted`, `Underlined`, `Spoiler`, `Link`, `Image`, `Code`, `Math`, `HtmlTag`, `FootnoteRef`, `SoftBreak`, `HardBreak`.

Two more are yours: `Raw`, for [HTML of your own](#a-renderer-of-your-own), and `Group`, for several nodes in the place of one.

## Changing a document

Each of these gives a new document, and the first one stays as it was:

| Method | Does |
|---|---|
| `with_links(fn(url) => ...)` | A new address for each link |
| `with_images(fn(url) => ...)` | A new address for each image |
| `filter(fn(node) => ...)` | Keeps the nodes your function says yes to, with what's in them |
| `render(kind, fn(node) => ...)` | Puts what your function gives in the place of each node of a kind |
| `map(fn(node) => ...)` | The same for every node, the inner ones first |
| `with_root(node)` | A tree of your own |

```binx
let doc = markdown.parse("[Le menu](/menu) ![](latte.jpg)\n\n---\n\nÀ *bientôt*")
  .with_links(fn(url) => "https://example.com" + url)
  .filter(fn(node) => node.kind != markdown.Divider)

doc.html()
```

Nodes are values, so a change is a copy:

```binx
// Every heading one level down, under the page's own title.
fn lower(node: markdown.Node) -> markdown.Node {
  var n = node
  n.level = node.level + 1
  n
}

markdown.parse("# Prix").render(markdown.Heading, lower).html()   // <h2>Prix</h2>
```

To make nodes, there are `markdown.Node(kind: ..., ...)`, `markdown.words(text)`, `markdown.group(nodes)` and `markdown.raw(html)`. `markdown.group([])` makes a node go away, and `markdown.group(node.children)` leaves what was inside it.

A node is checked like a visitor's text, also when the program made it: an address with `javascript:` in a `Link`, or a tag in an `HtmlTag`, does no harm. When the address or the tag is your own, `markdown.vouch(node, "myapp:open")` lets that one text through; it takes only a text the program wrote. `markdown.is_vouched(node, text)` says whether it does.

## A renderer of your own

`markdown.raw(html)` puts HTML in the page as it is. It takes HTML that is known to be safe, so escape what you add to it:

```binx
fn colored(code: markdown.Node) -> markdown.Node {
  markdown.raw("<pre class=\"code\">" + http.escape(code.text) + "</pre>")
}

markdown.parse(text).render(markdown.CodeBlock, colored).html()
```

Without the `http.escape`, this doesn't compile. [examples/comments.bx](examples/comments.bx) is a whole program that does this.

## A table of contents

```binx
let set = markdown.Options(heading_ids: true, toc_from: 2, toc_to: 3)
let doc = set.parse(text)

doc.toc()        // <ul> with a link to each heading, lists inside lists
doc.headings()   // the same as a List, to write it your own way
```

Or let the text say where it goes: with `toc_marker: "[TOC]"`, a paragraph that is only `[TOC]` becomes the table.

Two headings with the same words get `prix` and `prix-1`. With `attributes` on, `# Prix {#tarifs}` chooses its own id.

## Front matter

The package doesn't read it, so that you choose what does: [yaml](https://github.com/binx-packages/yaml) or [toml](https://github.com/binx-packages/toml).

```binx
type Page {
  title: String
  city: String = "Montreal"
}

let doc = markdown.Options(front_matter: true).parse(fs.read("menu.md"))
let page: Page = yaml.decode(doc.front_matter)   // doc.front_matter_kind is "yaml", "toml" or ""
let html = doc.html()                            // without the front matter
```

`doc.markdown()` writes it back as it was.

## Formatting a file

```binx
fs.write("menu.md", markdown.format(fs.read("menu.md")))
```

The same text always comes out the same way: `#` headings, `-` for lists, `**` and `*`, three backquotes, tables with their columns lined up, one empty line between blocks. What it says doesn't change, and formatting it again changes nothing.

Use the settings the file is read with: `markdown.github().format(text)`, and `front_matter: true` for files that have it. Without `footnotes`, for example, `[^1]` is only text, and its marks get escaped. A link by name, `[menu]` with `[menu]: /menu` further down, is written with its address: `[menu](/menu)`.

## Hostile text

- **Time.** The texts that are known to make Markdown readers slow (thousands of open brackets, stars, backquotes, quotes in quotes, tables without end) take a time that grows like their size. The tests check 34 kinds of them.
- **Size of the result.** One long address that a thousand links use by name can't make a small text into a huge page: see `max_growth` and `max_cells`.
- **Memory and depth.** `max_nesting` holds for the tree as well.
- **Links.** The scheme is checked after `&#106;`, `\` and the like are read, so `java&#115;cript:` is seen for what it is.
- **Attributes.** With `attributes` on, `onclick` and `style` are left out, whatever case they're written in.
- **Ids.** A visitor's heading can take an id your page uses. Set an `id_prefix` when you show their headings with ids.

A page made of several visitors' texts with footnotes needs a different `id_prefix` for each, or their footnotes have the same ids.

## Compared with Go and Rust

With [pulldown-cmark](https://github.com/pulldown-cmark/pulldown-cmark) 0.13.6, [comrak](https://github.com/kivikakk/comrak) 1.4.0, [goldmark](https://github.com/yuin/goldmark) 1.8.8 and [gomarkdown](https://github.com/gomarkdown/markdown) of December 2026, from their documentation and source. "Other" means that another package does it.

| | markdown (BinX) | pulldown-cmark | comrak | goldmark | gomarkdown |
|---|---|---|---|---|---|
| CommonMark | yes | yes | yes | yes | a setting |
| Tables, tasks, strikethrough | yes | yes | yes | yes | yes |
| Addresses by themselves | yes | no | yes | yes | yes |
| A visitor's HTML, at first | escaped | goes through | left out | left out | goes through |
| `javascript:` links, at first | no address | go through | no address | no address | go through |
| Safe HTML has a type | yes | no | no | no | no |
| Footnotes | yes | yes | yes | yes | yes |
| Ids made from headings | yes | no | yes | yes | yes |
| Table of contents | yes | no | no | other | yes |
| Definitions | yes | yes | yes | yes | yes |
| Alerts | yes | yes | yes | other | no |
| Smart quotes | yes, any quotes | yes | yes | yes, any quotes | yes |
| Attributes | headings, links, images | headings | headings, links, code | headings | blocks, words |
| Formulas | yes | yes | yes, also LaTeX's `\(` | other | yes |
| Emoji names | yes | no | yes | other | no |
| Wikilinks | yes | yes | yes | other | no |
| Spoilers, underline, highlight | yes | no | yes | no | no |
| Front matter kept apart | yes | yes | yes | other | no |
| A tree to change | yes | no, events | yes | yes | yes |
| Writes Markdown | yes | other | yes | no | yes |
| Your own renderer for a kind of node | yes | through events | yes | yes | yes |
| Your own syntax | no | no | no | yes | yes |
| Place in the source | the line of each block | to the byte | lines and columns | to the byte | no |
| Grid tables, `>>>` quotes, inline footnotes | no | no | yes | no | no |
| XML output | no | no | yes | no | no |

## Speed

The same work on the same texts: CommonMark's specification (205 KB of Markdown, read from the disk each time), and a comment of one line. The best of 3 runs of about a second, taking turns, on an Apple M1 that other programs were also using (BinX 0.1.0, Go 1.25.4, Rust 1.100.1). Less is better:

| | markdown (BinX) | pulldown-cmark | comrak | goldmark | gomarkdown |
|---|---|---|---|---|---|
| CommonMark | 1.00 ms | **0.77 ms** | 1.80 ms | 2.97 ms | |
| With GitHub's additions | 0.98 ms | **0.75 ms** | 1.91 ms | 4.07 ms | 3.53 ms |
| A tree, and the addresses of its links | 2.17 ms | 0.49 ms, without a tree | **1.38 ms** | 2.93 ms | |
| A comment of one line | 3.7 µs | **0.74 µs** | 1.7 µs | 4.0 µs | 4.6 µs |

pulldown-cmark is the fastest: it gives events one by one and never makes a tree. For a short comment this package loses to both Rust ones, because most of the 3.7 µs goes to getting the settings ready. comrak is faster at making a tree. gomarkdown ran with its own default extensions, which aren't quite GitHub's.

`bench/run.sh` runs them all again.

## Limits

- **No syntax of your own.** goldmark and gomarkdown let a program add new marks. Here you can change the tree after reading, but not the reading.
- **Not there:** comrak's grid tables, multi-line quotes (`>>>`), inline footnotes (`^[...]`), directives, attributes on code, greentext, subtext and XML output; mmark's includes and captions in gomarkdown; goldmark's settings for line breaks between Chinese or Japanese characters.
- **Nodes know their line, not their column.** Nodes in a sentence have no place at all.
- **The whole text is in memory.** There's no reading from a stream.
- **`format` can be wrong about many marks in a row.** In random texts made mostly of `*` and `_`, about 1 in 1,000 says something slightly different after `format`. In 1,159 real files, none did. Links by name are written with their address, and a definition that nothing uses goes away.
- **Building takes longer.** The package is a few big loops that the compiler works hard on: a program that uses it takes about 13 seconds to build on an Apple M1.

## Tests

```sh
./test.sh
```

It runs every line of the package (100% is required), with:

- every example of the CommonMark 0.31.2 specification (652) and of GitHub's (672), and the tests of cmark and cmark-gfm (111);
- the same texts through the tree and back, and through `format`, with three groups of settings;
- 35 attacks and 4,000 random texts made of dangerous parts, whose HTML is searched for anything that could run;
- 34 kinds of hostile texts, in two sizes, with the time each one takes.

`interop/compare.sh` compares with comrak on random texts. In the last run, 312 of 100,000 gave other HTML with CommonMark alone. The ones we looked at are where comrak reads the specification in another way than cmark, its reference program: `<!a>` in a sentence, `---` right after a definition, or `<b>` alone on a line that goes on with a paragraph. With GitHub's additions it was 504 of 100,000: also `- [x]` with no text after it, and `www.a.bc_`.

While the package was made, it was also compared with cmark 0.31.1 itself: on 1,159 Markdown files from other projects there was no difference.

## License

[Apache License 2.0](LICENSE). The specifications and tests in `testdata/` have their own licenses: see [NOTICE](NOTICE).
