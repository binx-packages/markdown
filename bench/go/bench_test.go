// The Go side of markdown_bench.bx, with goldmark and gomarkdown.
//
//	go test -bench .
package markdownbench

import (
	"bytes"
	"os"
	"testing"

	gomarkdown "github.com/gomarkdown/markdown"
	"github.com/yuin/goldmark"
	"github.com/yuin/goldmark/ast"
	"github.com/yuin/goldmark/extension"
	"github.com/yuin/goldmark/text"
)

const comment = "Bonjour **Montréal**, voici [un lien](https://montreal.ca) et du `code`."

var plain = goldmark.New()
var github = goldmark.New(goldmark.WithExtensions(extension.GFM))

func spec(b *testing.B) []byte {
	t, err := os.ReadFile("../../tests/data/commonmark/spec.txt")
	if err != nil {
		b.Fatal(err)
	}
	return t
}

func convert(b *testing.B, md goldmark.Markdown, t []byte) {
	var out bytes.Buffer
	if err := md.Convert(t, &out); err != nil {
		b.Fatal(err)
	}
}

func BenchmarkGoldmarkCommonmark(b *testing.B) {
	for i := 0; i < b.N; i++ {
		convert(b, plain, spec(b))
	}
}

func BenchmarkGoldmarkGithub(b *testing.B) {
	for i := 0; i < b.N; i++ {
		convert(b, github, spec(b))
	}
}

func BenchmarkGoldmarkLinksOfATree(b *testing.B) {
	size := 0
	for i := 0; i < b.N; i++ {
		tree := github.Parser().Parse(text.NewReader(spec(b)))
		ast.Walk(tree, func(n ast.Node, entering bool) (ast.WalkStatus, error) {
			if link, ok := n.(*ast.Link); ok && entering {
				size += len(link.Destination)
			}
			return ast.WalkContinue, nil
		})
	}
}

func BenchmarkGoldmarkComment(b *testing.B) {
	for i := 0; i < b.N; i++ {
		convert(b, github, []byte(comment))
	}
}

func BenchmarkGomarkdownGithub(b *testing.B) {
	for i := 0; i < b.N; i++ {
		gomarkdown.ToHTML(spec(b), nil, nil)
	}
}

func BenchmarkGomarkdownComment(b *testing.B) {
	for i := 0; i < b.N; i++ {
		gomarkdown.ToHTML([]byte(comment), nil, nil)
	}
}
