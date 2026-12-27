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
- **More to write with, each behind a setting.** Footnotes, heading ids, a table of contents, alerts, definitions, front matter, attributes, formulas, emoji names, smart quotes, directives, drawn tables and others.
- **Your own syntax.** A mark like `@ana` or a block like `???` is a function of yours.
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
- [Settings used many times](#settings-used-many-times)
- [Your own syntax](#your-own-syntax)
- [Words, and an excerpt](#words-and-an-excerpt)
- [The tree](#the-tree)
- [Changing a document](#changing-a-document)
- [A renderer of your own](#a-renderer-of-your-own)
- [Where nodes stand, and XML](#where-nodes-stand-and-xml)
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
| `markdown.everything()` | Everything in the next table but `greentext`, `cjk_...` and `underline`, with `[TOC]` for the table of contents |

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
| `attributes` | `false` | `# Prix {#prix .big}`, `[a](b){.button title="Go"}`, `` `x`{.php} `` and after a code block's language |
| `math` | `false` | `$x^2$` and `$$x^2$$`, left as text for a library in the page |
| `latex_math` | `false` | The same between `\(` and `\)`, or `\[` and `\]` |
| `emoji` | `false` | `:coffee:`, with GitHub's 1,913 names |
| `superscript`, `subscript` | `false` | `x^2^`, `H~2~O` |
| `highlight`, `insert` | `false` | `==marked==`, `++added++` |
| `underline` | `false` | `__text__` is underlined and not bold |
| `spoilers` | `false` | <code>&#124;&#124;hidden&#124;&#124;</code>, in a `<span class="spoiler">` |
| `wikilinks` | `false` | `[[page]]` and <code>[[page&#124;words]]</code> |
| `inline_footnotes` | `false` | `text^[the note, right here]` |
| `fenced_quotes` | `false` | A quote between two lines of `>>>`; `>>> [!NOTE]` with `alerts` on |
| `directives` | `false` | A `<div class="note">` between `::: note` and `:::` |
| `grid_tables` | `false` | [Tables drawn](#drawn-tables) with `+---+`, with lists and several rows or columns in a cell |
| `markdown_in_html` | `false` | Markdown inside a tag with `markdown="1"`: `<div markdown="1">` |
| `title_block` | `false` | `% The title` on the first lines: a heading with the class `title` |
| `subtext` | `false` | `-# small print`, in a `<sub>` |
| `greentext` | `false` | `>like this`, without a space, stays text: only `> ` starts a quote |
| `cjk_breaks` | `markdown.Keep` | A line break between two Chinese or Japanese characters goes away with `markdown.Between`, and beside one with `markdown.Beside`. Korean has spaces, so it keeps them |
| `cjk_spaces` | `false` | `\ ` (with a space) gives nothing: it only separates a mark from the letters beside it |
| `cjk_emphasis` | `false` | `**「東京」**です` is bold, though no space stands around it |
| `marks`, `blocks` | `[]` | [Your own syntax](#your-own-syntax) |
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
| `positions` | `false` | `xml()` says where each node stands |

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

### Drawn tables

With `grid_tables`, a cell holds anything a page can, and `format` draws the lines again when a word gets longer:

```markdown
+---------+------+
| Boisson | Prix |
+=========+=====:+
| - Latte | 5 $  |
| - Moka  |      |
+---------+------+
| Taxes en sus   |
+----------------+
```

A line of `=` ends the head, and a second one starts the foot. A `:` on that line aligns the column.

## Settings used many times

Settings take about a microsecond to get ready, as long as a short comment takes to read. For a page of comments, do it once:

```binx
let comments = markdown.with(markdown.Options(emoji: true, link_rel: "nofollow"))

for comment in all {
  parts.push(comments.html(comment.text))
}
```

What `markdown.with` gives has the same methods as the settings. `markdown.html(text)` and `markdown.inline(text)` are ready from the start.

## Your own syntax

A mark in a sentence is the text it starts with, and a function. Yours gets the paragraph's text and the place of the mark in it, and gives where it ends and the node it becomes, or `none` when it isn't one after all:

```binx
// @ana leads to her page.
fn person(text: String, at: Int) -> markdown.Found? {
  var end = at + 1
  while end < text.len() and text.byte(end) >= 97 and text.byte(end) <= 122 {
    end++
  }
  if end == at + 1 {
    return none
  }
  let name = text.slice(at + 1, end)
  markdown.Found(end, markdown.Node(kind: markdown.Link, url: "/people/{name}", children: [markdown.words("@{name}")]))
}

let set = markdown.Options(marks: [markdown.Mark("@", person)])
set.html("Merci **@ana** !")   // <p>Merci <strong><a href="/people/ana">@ana</a></strong> !</p>
```

Your function isn't asked about code, addresses or `\@`.

A block is the text its first line starts with, the text of its last line, and a function. It gets what follows on the first line, and the lines between:

```binx
fn details(title: String, body: String) -> markdown.Node {
  markdown.group([
    markdown.raw("<details>\n<summary>" + http.escape(title) + "</summary>\n"),
    markdown.parse(body).root(),
    markdown.raw("</details>\n"),
  ])
}

let set = markdown.Options(blocks: [markdown.Block("???", "???", details)])
set.html("??? Allergènes\nLait, *noix*\n???")
```

```html
<details>
<summary>Allergènes</summary>
<p>Lait, <em>noix</em></p>
</details>
```

With `""` as its end, a block goes on to the next empty line. What your functions give is checked like any [node made by the program](#changing-a-document), so a visitor's `??? <script>` does no harm.

A text with such settings goes through the tree, which takes three to four times as long. Without them, nothing changes.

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
| `place(node)` | [Where it stands](#where-nodes-stand-and-xml) in the text |
| `xml()` | The tree [as XML](#where-nodes-stand-and-xml) |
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
| `text` | `Text`, `Code`, `CodeBlock`, `Math`, `MathBlock`, `HtmlTag`, `HtmlBlock`, `Alert`, `Footnote`, `FootnoteRef`, `Directive`, `HtmlBox`, `Table` | Its text; an alert's kind (`note`); a footnote's name; a directive's words; a box's tag; `grid` for a drawn table |
| `url`, `title` | `Link`, `Image` | `title` is also an `Alert`'s |
| `level` | `Heading` | 1 to 6 |
| `language` | `CodeBlock` | All that stands after the three backquotes |
| `start` | `NumberedList` | Its first number |
| `loose` | lists, `Meaning` | Its items are paragraphs |
| `checked` | `Item` | A `Bool?`: `none` without a box |
| `align` | `Cell` | `left`, `center`, `right`, or nothing |
| `header`, `footer` | `Row` | It's in the table's head, or in a drawn table's foot |
| `columns`, `rows` | `Cell` | How many it takes in a drawn table |
| `wide` | `Math` | Written between two `$$` |
| `id`, `classes`, `attributes` | `Heading`, `Link`, `Image`, `Code`, `CodeBlock`, `Directive` | A `String`, a `List[String]`, a `Map[String, String]` |
| `from`, `to` | all | Where it stands in the text, in bytes, for `document.place(node)` |

`node.plain()` gives a node's words without marks.

The kinds of blocks: `Page`, `Paragraph`, `Heading`, `Quote`, `Alert`, `BulletList`, `NumberedList`, `Item`, `CodeBlock`, `HtmlBlock`, `MathBlock`, `Divider`, `Table`, `Row`, `Cell`, `Definitions`, `Term`, `Meaning`, `Footnote`, `Directive`, `HtmlBox` (a tag with `markdown="1"`), `Subtext`.

And in a sentence: `Text`, `Bold`, `Italic`, `Strike`, `Superscript`, `Subscript`, `Highlight`, `Inserted`, `Underlined`, `Spoiler`, `Link`, `Image`, `Code`, `Math`, `HtmlTag`, `FootnoteRef`, `SoftBreak`, `HardBreak`.

Three more are yours: `Raw`, for [HTML of your own](#a-renderer-of-your-own), `Group`, for several nodes in the place of one, and `Own`, around what [your own syntax](#your-own-syntax) gave.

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

## Where nodes stand, and XML

`document.place(node)` gives the line and the column where a node starts and ends, for an editor or a message about a mistake. Both count from 1, and a column is a byte, as in comrak and cmark: `é` takes two.

```binx
let doc = markdown.parse("Le menu\n[est ici](/menu)")
let place = doc.place(doc.links()[0])

print("{place.line}:{place.column}")            // 2:1
print("{place.end_line}:{place.end_column}")    // 2:16
```

A node that the program made has no place: all four are 0.

`document.xml()` writes the tree for a program in another language, with the names that CommonMark's own tools and comrak use. With the setting `positions: true`, each node also has its `sourcepos`.

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE document SYSTEM "CommonMark.dtd">
<document xmlns="http://commonmark.org/xml/1.0">
  <paragraph>
    <text xml:space="preserve">Un </text>
    <emph>
      <text xml:space="preserve">latte</text>
    </emph>
  </paragraph>
</document>
```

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

The same text always comes out the same way: `#` headings, `-` for lists, `**` and `*`, three backquotes, tables with their columns lined up, one empty line between blocks. What it says never changes: `format` reads what it wrote, and the few texts that it can't say another way come back as they were. Formatting again changes nothing.

Use the settings the file is read with: `markdown.github().format(text)`, and `front_matter: true` for files that have it. Without `footnotes`, for example, `[^1]` is only text, and its marks get escaped. A link by name, `[menu]` with `[menu]: /menu` further down, is written with its address: `[menu](/menu)`.

## Hostile text

- **Time.** The texts that are known to make Markdown readers slow (thousands of open brackets, stars, backquotes, quotes in quotes, tables without end) take a time that grows like their size. The tests check 51 kinds of them.
- **Size of the result.** One long address that a thousand links use by name can't make a small text into a huge page: see `max_growth` and `max_cells`.
- **Memory and depth.** `max_nesting` holds for the tree as well.
- **Links.** The scheme is checked after `&#106;`, `\` and the like are read, so `java&#115;cript:` is seen for what it is.
- **Tags with Markdown.** With `markdown_in_html` on, a visitor's `<div markdown="1">` still comes out as text, and what's in it as Markdown.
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
| Attributes | headings, links, images, code, directives | headings | headings, links, code | headings | blocks, words |
| Formulas, also LaTeX's `\(` | yes | only `$` | yes | other | yes |
| Emoji names | yes | no | yes | other | no |
| Wikilinks | yes | yes | yes | other | no |
| Spoilers, underline, highlight | yes | no | yes | no | no |
| Front matter kept apart | yes | yes | yes | other | no |
| A tree to change | yes | no, events | yes | yes | yes |
| Writes Markdown | yes | other | yes | no | yes |
| Your own renderer for a kind of node | yes | through events | yes | yes | yes |
| Your own syntax | yes | no | no | yes | yes |
| Place in the source | lines and columns | to the byte | lines and columns | to the byte | no |
| Drawn tables, `>>>` quotes, inline footnotes | yes | no | yes | no | inline footnotes |
| Directives | yes | no | yes | other | no |
| Title block, Markdown inside HTML | yes | no | no | no | yes |
| Chinese and Japanese | line breaks and marks | no | marks | line breaks; marks: other | no |
| XML output | yes | no | yes | no | no |

## Speed

The same work on the same texts: CommonMark's specification (205 KB of Markdown, read from the disk each time), and a comment of one line. The best of 3 runs of about a second, taking turns, on an Apple M1 that other programs were also using a little (BinX 0.1.0, Go 1.25.4, Rust 1.100.1). Less is better:

| | markdown (BinX) | pulldown-cmark | comrak | goldmark | gomarkdown |
|---|---|---|---|---|---|
| CommonMark | 0.93 ms | **0.72 ms** | 1.69 ms | 2.56 ms | |
| With GitHub's additions | 0.96 ms | **0.73 ms** | 1.79 ms | 3.16 ms | 2.96 ms |
| A tree, and the addresses of its links | 2.40 ms | 0.48 ms, without a tree | **1.33 ms** | 2.58 ms | |
| A comment of one line | 1.58 µs | **0.70 µs** | 1.68 µs | 3.42 µs | 3.93 µs |

pulldown-cmark is the fastest: it gives events one by one and never makes a tree. comrak is faster at making a tree: here each of its 6,465 nodes is a value of its own, and nearly half of the time goes to freeing them. gomarkdown ran with its own default extensions, which aren't quite GitHub's.

A setting that is off costs nothing you would notice: with all the ones of this package, the HTML of the same text takes 1% longer than before most of them existed.

`bench/run.sh` runs them all again.

## Limits

What the package does in another way than you may expect:

- **The whole text is in memory.** There's no reading from a stream.
- **`format` keeps the meaning, not the letters.** A link by name is written with its address, and a definition that nothing uses goes away. `1)` becomes `1.`, and a line isn't wrapped at a width.
- **`format` may leave a text alone.** A few texts can only be written the way they are: then `format` gives them back unchanged. It takes strange HTML, such as a `<!--` that never ends in a list: 15 of 100,000 random texts made for that, and none of 1,159 real files. `document.markdown()`, which has no text to give back, writes those few slightly differently.
- **A drawn table without a cell** gets an empty one when it's written again.
- **Places are the marks' own.** A list or a quote ends with its last words, not with an empty `>` after them. Columns count bytes. Only `xml()` writes the places; the HTML has no `data-sourcepos`.
- **`>>>` and `:::` go up to three spaces in,** like every other block. comrak also takes some that are further in.
- **A footnote can't be inside another one's `^[...]`.** The inner one stays text.
- **One pair of braces for each thing.** In `{#a}{.b}` the second pair is text.
- **`xml()` leaves out attributes other than ids and classes.**
- **Your own marks and blocks** can't change how the package's own syntax is read, and a block of yours can't go on under a list's item by its indent alone: its last line ends it.
- **Building takes longer.** The package is a few big loops that the compiler works hard on: a program that uses it takes about 5 seconds to build on an Apple M1. `binx build` also prints about 100 lines that start with `@noinline`: they say which functions of the package are kept apart to build faster, and there's nothing to do about them.

What others have and this package doesn't:

- **comrak:** Obsidian's callouts, comments (`%%`), block ids and embeds; formulas in `` $`x`$ ``; Phoenix's HEEx tags; tasks inside a table's cell and boxes with another letter than `x`; `[[words|page]]`, with the page last; a caption for each image; the widths of a drawn table's columns in the HTML; a function that is asked about links by name that nothing defines; no setext headings, no empty links, a default language, a width and other marks for lists as settings.
- **gomarkdown:** including files, and mmark's captions, asides, citations and callouts; fractions such as `1/2` as one character; attributes on a line of their own before any block; dashes as in LaTeX; a complete page around the HTML; `lazy` for every image, and a start for addresses like `/menu` (`render` and `with_links` do these two).
- **goldmark:** a function of your own that chooses the ids of headings; the packages that others wrote for it.
- **pulldown-cmark:** reading events one by one without a tree or HTML, which takes less memory.

## Tests

```sh
./test.sh
```

It runs every line of the package (100% is required), with:

- every example of the CommonMark 0.31.2 specification (652) and of GitHub's (672), and the tests of cmark and cmark-gfm (111);
- the same texts through the tree and back, and through `format`, with three groups of settings;
- 50 attacks and 7,000 random texts made of dangerous parts, whose HTML is searched for anything that could run;
- 22,000 random texts of marks, lines and drawings, which have to say the same after `format`;
- 51 kinds of hostile texts, in two sizes, with the time each one takes.

`interop/compare.sh` compares with comrak on random texts. In the last run, 351 of 100,000 gave other HTML with CommonMark alone, and 579 with GitHub's additions.

On the same 100,000 texts, 273 gave other HTML than cmark 0.31.1, the C program that the specification comes with. Most are a line of `---` right after a definition: cmark makes it words, and this package a line across the page, as commonmark.js does. In the others we looked at, the package does what the specification says and cmark doesn't: `<!a"]]>` in a sentence is HTML, for example. On 1,159 Markdown files from other projects, cmark and this package gave the same HTML.

While the package was made, the other syntax was compared with comrak too: 20,000 random texts for each setting that both have, and 6,500 drawn tables.

## License

[Apache License 2.0](LICENSE). The specifications and tests in `testdata/` have their own licenses: see [NOTICE](NOTICE).
