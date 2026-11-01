# OECDdata validation records

The current candidate is 0.3.4. Its executed checks and remaining limitations
are recorded in the check report accompanying the release artifacts. A built
archive and a configured CI workflow are not evidence that a hosted check ran.

## CRAN-requested documentation correction, 1 November 2026

The DESCRIPTION now uses (OECD), (SDMX) and (REST), leaving those acronyms
unquoted as requested by CRAN. Package/software names retain single quotes.
This wording-only revision remains version 0.3.4 and preserves every C,
R, test, help and vignette file of the earlier archive.

The revised source archive is 101242 bytes, SHA-256 `cb8c6db27fd9b53eacd834cbb9ead7cc66111a4236831817f193c7255eff277f`.
The check results listed below were obtained with the earlier 0.3.4 archive,
which differs only in the three DESCRIPTION acronym quotation marks; they
are not presented as checks run on the revised archive.

## 0.3.4 checks on 31 October 2026

- The exact source archive passed `R CMD check --as-cran --run-donttest` with
  0 errors, 0 warnings and 3 notes on R 4.3.3 / Ubuntu 24.04. Vignettes, the
  indexed PDF manual, HTML validation, examples and tests completed.
- All 461 test assertions passed with libxml2 2.9.14 and again with libxml2
  2.15.2. The original 0.3.3 handler failure was reproduced with 2.15.2 before
  verifying the fix. One live-network test is intentionally opt-in.
- Valgrind 3.22.0 passed the complete suite and examples against libxml2
  2.15.2: zero errors and zero definitely, indirectly or possibly lost bytes,
  with no suppressions. All 15 malformed native input checks remain strict.
- With testthat and withr absent from an isolated mandatory-dependency library,
  the vignette rebuilt successfully: 0 errors, 0 warnings, one expected note
  for those deliberately absent suggested packages.
- All 22 Windows configuration discovery/quoting regressions passed, along
  with shell portability checks. Native Windows results are a separate check.
- Fresh XML benchmarks verified output parity and retained the C speed gains;
  see `PERFORMANCE.md` for inputs, timings and scope.

The three local CRAN-style notes concern a one-day interval since the previous
CRAN release, unavailable external clock verification, and Ubuntu R's own
`-mno-omit-leaf-frame-pointer` compiler flag. The manual was built with
`R_RD4PDF=times,hyper`, selecting locally available fonts. Incoming checking
was enabled. See `cran-comments.md` for maintainer submission notes.

The exact checked archive was uploaded to win-builder for R-release, R-devel
and R-oldrelease. Upload acknowledgments are recorded in the check report;
the resulting check reports are returned to the maintainer by email.
The originally checked archive was 101338 bytes, with SHA-256
`edc7b5b88b272ba5fd7eb3624fc3a2cb38c5f2de2f3eb58d2328012c64ce8c0c`.
It supersedes an earlier same-version candidate whose additional test directly
triggered a fatal-error leak in xml2 1.3.6. A dependency-only reproduction
confirmed that allocation ownership. The final test compares xml2's recoverable
warnings before and after native parsing, retaining the coexistence check.
The earlier 19-platform R-hub run and uploaded diagnostic bundle concern
0.3.3. A fresh 0.3.4 R-hub run requires the maintainer's R-hub verification
token; `tools/recheck-rhub.R` submits the exact archive after verifying its
SHA-256. Macbuilder upload instructions are included in the check report.

## Release reproduction

From the complete GitHub source tree, with the package dependencies, Python 3,
Pandoc and the R build tools installed:

```sh
python3 tools/ci/check-configure-win.py
python3 tools/prepare-distributions.py --output ../OECDdata-release --build-cran
R CMD check --as-cran ../OECDdata-release/cran/OECDdata_0.3.4.tar.gz
```

The distribution builder verifies identical shared runtime, native build,
help, vignette, fixture and test files between the two variants. It records
SHA-256 hashes and checks that the built CRAN archive contains the staged
source files. The full GitHub ZIP additionally contains maintainer tools,
benchmarks, historical validation records and native binary release workflows.

## Historical evidence

Historical records below retain their original versions, environments and
limitations. They must not be read as fresh results for 0.3.4.

- `validation/0.3.1-validation.md`: Windows source-configuration repair.
- `validation/0.3.0-validation.md`: initial native XML implementation.
- `validation/0.2.5-validation.md`: earlier R implementation.
- `PERFORMANCE.md`: current 0.3.4 XML timings and historical 0.3.0 public-call timings.

## Hosted build coverage

`release-binaries.yaml` retains native Windows, Ubuntu 24.04 and macOS 15 jobs,
each for x86_64 and ARM64. Each binary must be reinstalled, checked for the
expected machine architecture and tested before the publication job runs.
The source-install workflow separately exercises Windows Rtools discovery
with normal and deliberately unusable pkg-config.

The development check workflow runs R CMD check on Windows, macOS and Linux,
plus older and development R versions. Manual construction and additional
maintainer diagnostics have separate jobs. Their results must be inspected
for the version and commit being released.
