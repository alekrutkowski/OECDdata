# Run in an interactive R session from the directory containing the tarball:
#   source("recheck-rhub.R")          # standalone download
#   source("tools/recheck-rhub.R")    # complete GitHub source tree
# Keep the checked tarball in R's current working directory.
# R-hub runner documentation: https://r-hub.github.io/rhub/

(function(path = "OECDdata_0.3.4.tar.gz") {
  if (!file.exists(path)) stop("Place OECDdata_0.3.4.tar.gz in the working directory first.")
  path <- normalizePath(path, winslash = "/", mustWork = TRUE)
  packages <- c("rhub", "digest")
  missing <- packages[!vapply(packages, requireNamespace, logical(1), quietly = TRUE)]
  if (length(missing)) install.packages(missing, repos = "https://cloud.r-project.org")
  required_api <- c("rc_submit", "rc_new_token", "rc_list_local_tokens")
  if (!all(required_api %in% getNamespaceExports("rhub")))
    stop("Update rhub with install.packages('rhub'), restart R, then run this script again.")
  expected <- "cb8c6db27fd9b53eacd834cbb9ead7cc66111a4236831817f193c7255eff277f"
  if (!identical(digest::digest(file = path, algo = "sha256"), expected))
    stop("This is not the 0.3.4 CRAN-wording release archive; its SHA-256 differs.")

  email <- "alek.rutkowski@gmail.com"
  tokens <- rhub::rc_list_local_tokens()
  verified <- any(tokens$email == email, na.rm = TRUE)
  rm(tokens)
  if (!verified) {
    if (!interactive()) stop("Run this script in interactive R to verify the maintainer email with R-hub.")
    rhub::rc_new_token(email = email)
  }

  platforms <- c("linux", "windows", "macos", "macos-arm64", "m1-san",
    "gcc16", "clang23", "gcc-asan", "clang-asan", "clang-ubsan", "lto",
    "valgrind", "nosuggests", "ubuntu-release", "ubuntu-next",
    "ubuntu-clang", "donttest", "rchk", "vnu")
  if (!identical(digest::digest(file = path, algo = "sha256"), expected))
    stop("The archive changed during setup; download the checked release again.")
  receipt <- rhub::rc_submit(path = path, platforms = platforms,
    email = email, confirmation = TRUE)
  public_fields <- c("result", "repo_url", "actions_url", "id", "name")
  print(receipt[intersect(public_fields, names(receipt))])
})()
