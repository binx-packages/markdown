// The Rust side of markdown_bench.bx, with pulldown-cmark and comrak.
//
//   cargo run --release
//   cargo run --release -- github in.txt out.txt    comrak, for interop/
use comrak::nodes::NodeValue;
use pulldown_cmark::{Event, Options, Parser, Tag};
use std::hint::black_box;
use std::time::Instant;

const COMMENT: &str = "Bonjour **Montréal**, voici [un lien](https://montreal.ca) et du `code`.";

// The best of what about a second of calls takes, for each `calls` of them.
fn time(name: &str, calls: u32, work: impl Fn() -> usize) {
    let mut best = f64::MAX;
    let start = Instant::now();
    while start.elapsed().as_millis() < 1000 {
        let one = Instant::now();
        for _ in 0..calls {
            black_box(work());
        }
        best = best.min(one.elapsed().as_secs_f64() * 1e6 / calls as f64);
    }
    println!("{name:32} {best:.2} us/call");
}

fn spec() -> String {
    std::fs::read_to_string("tests/data/commonmark/spec.txt").unwrap()
}

fn pulldown(text: &str, options: Options) -> usize {
    let mut out = String::new();
    pulldown_cmark::html::push_html(&mut out, Parser::new_ext(text, options));
    out.len()
}

fn github() -> comrak::Options<'static> {
    let mut o = comrak::Options::default();
    o.extension.table = true;
    o.extension.strikethrough = true;
    o.extension.tasklist = true;
    o.extension.autolink = true;
    o
}

fn main() {
    let args: Vec<String> = std::env::args().collect();
    if args.len() == 4 {
        let mut o = if args[1] == "github" { github() } else { comrak::Options::default() };
        o.render.r#unsafe = true;
        let text = std::fs::read_to_string(&args[2]).unwrap();
        let all: Vec<String> = text.split("␞\n").map(|t| comrak::markdown_to_html(t, &o)).collect();
        std::fs::write(&args[3], all.join("␞\n")).unwrap();
        return;
    }

    let gfm = Options::ENABLE_TABLES | Options::ENABLE_TASKLISTS | Options::ENABLE_STRIKETHROUGH;
    time("pulldown-cmark commonmark", 1, || pulldown(&spec(), Options::empty()));
    time("pulldown-cmark github", 1, || pulldown(&spec(), gfm));
    time("pulldown-cmark links, no tree", 1, || {
        Parser::new_ext(&spec(), gfm)
            .map(|e| match e {
                Event::Start(Tag::Link { dest_url, .. }) => dest_url.len(),
                _ => 0,
            })
            .sum()
    });
    time("pulldown-cmark comment", 1000, || pulldown(COMMENT, gfm));

    let plain = comrak::Options::default();
    let github = github();
    time("comrak commonmark", 1, || comrak::markdown_to_html(&spec(), &plain).len());
    time("comrak github", 1, || comrak::markdown_to_html(&spec(), &github).len());
    time("comrak links of a tree", 1, || {
        let arena = comrak::Arena::new();
        let root = comrak::parse_document(&arena, &spec(), &github);
        root.descendants()
            .map(|n| match &n.data.borrow().value {
                NodeValue::Link(link) => link.url.len(),
                _ => 0,
            })
            .sum()
    });
    time("comrak comment", 1000, || comrak::markdown_to_html(COMMENT, &github).len());
}
