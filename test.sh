#!/bin/sh
# Runs the package's tests with coverage: ./test.sh [binx test arguments]
#
# Every line must run (100%). tests/data/ holds the examples of the CommonMark
# and GitHub specifications, and cmark's own tests; tests/suite_test.bx runs them.
set -eu
cd "$(dirname "$0")"

binx test --coverage --min 100 "$@"
