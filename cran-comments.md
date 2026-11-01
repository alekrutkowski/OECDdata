# OECDdata 0.3.4 resubmission notes

Following Konstanze Lauseker's request of 30 October 2026, the DESCRIPTION
now leaves the acronyms OECD, SDMX and REST unquoted, while retaining single
quotes around package names ('eurodata' and 'data.table'). This changes
documentation only and keeps the package version at 0.3.4.

This update responds to the CRAN request of 31 October 2026 concerning the
M1mac additional issue in 0.2.5. The test compared a not-yet-created cache path
with a temporary directory whose spelling differed through a symlink.
The regression now compares normalized existing parent directories and reports
raw paths, existence and canonical parents on failure. Deferred cache creation
is retained. The directory-alias test also verifies cleanup, using Windows
junctions and Unix symlinks as appropriate.

The update retains the native C XML extraction engine and Windows libxml2
discovery fixes developed after 0.2.5. Detailed R-hub checks of 0.3.3 identified
an interaction between libxml2 2.15.2 error-suppression flags and handlers
installed by xml2. The flags bypassed the intended local callback. The update
uses the local callback directly, preserves cleanup and strict parse failures,
and adds regressions for error recovery and warning isolation.

Both knitr and rmarkdown are now declared in VignetteBuilder. The test harness
uses one data.table thread and restores the prior setting, avoiding a retained
OpenMP worker allocation during memory checks.

## Checks completed locally

- R CMD check --as-cran --run-donttest on the exact source archive, with full
  vignette rebuild, indexed PDF manual and HTML validation: 0 errors,
  0 warnings, 3 notes.
- Complete test suite against libxml2 2.9.14 and 2.15.2: 461 passing assertions,
  no failures or warnings, one intentional live-network skip.
- Valgrind 3.22.0 with libxml2 2.15.2: the complete suite and examples exit
  successfully with zero errors and zero definitely, indirectly or possibly
  lost bytes. No suppressions were used.
- Isolated mandatory-dependency and vignette-builder library, without testthat
  or withr: 0 errors, 0 warnings, one expected note for those absent Suggests;
  the vignette rebuild succeeds.
- All 22 Windows configuration discovery and quoting regressions pass. Native
  Windows source compilation is checked separately by the Windows builders.

The three local --as-cran notes are:

1. Days since last update: 1. This prompt update responds to the CRAN request.
2. The check host could not verify current time through R's external time check.
3. Ubuntu's R installation supplies -mno-omit-leaf-frame-pointer in its default
   compiler flags. The package does not add that flag.

The check used R 4.3.3 and R_RD4PDF=times,hyper because the default Inconsolata
font is unavailable on the local host. The indexed manual was produced and
validated. Incoming checks remained enabled.

## Hosted checks to record before submission

The previously checked 0.3.4 source archive was uploaded to win-builder
R-release, R-devel and R-oldrelease. Those acknowledgments refer to the
101338-byte archive with SHA-256 edc7b5b88b272ba5fd7eb3624fc3a2cb38c5f2de2f3eb58d2328012c64ce8c0c.
The CRAN-requested wording-only archive provided for this resubmission is
101242 bytes, SHA-256 cb8c6db27fd9b53eacd834cbb9ead7cc66111a4236831817f193c7255eff277f.
Earlier checks and win-builder receipts concern the pre-correction archive;
the wording-only archive requires its own R CMD check and hosted checks.
Use the later submissions; an earlier same-version candidate was superseded
by a test-only revision before these final validations.

The supplied R-hub results are for 0.3.3. Its macOS x86_64, macOS ARM64,
macOS sanitizer, Windows, GCC sanitizer, GCC16, rchk and HTML-validator jobs
completed successfully. Its remaining package failures have been reproduced
and corrected locally. Two jobs stopped before package checking because
dependency shared libraries were unavailable in their runners.

Record the new 0.3.4 Windows, macbuilder and R-hub results here before submitting
to CRAN. This file is a maintainer draft and is excluded from the CRAN tarball.
