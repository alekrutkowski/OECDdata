#!/usr/bin/env python3
"""Stage matching CRAN/GitHub variants and optionally build the CRAN tarball.

Run from the repository root:
  python3 tools/prepare-distributions.py --output ../OECDdata-release --build-cran
Only Python's standard library is needed for staging. Building additionally
requires R and the package's vignette build dependencies, including Pandoc.
"""

import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import stat
import subprocess
import tarfile
import zipfile


CRAN_EXCLUDED_TOP = {
    ".github", ".gitignore", ".Rbuildignore", "LICENSE.md", "tools",
    "cran-comments.md", "VALIDATION.md", "CONTRIBUTING.md", "OECDdata.Rproj",
}
CRAN_EXCLUDED_INST = {"benchmarks", "validation", "PERFORMANCE.md", "VALIDATION.md"}
GENERATED_PARTS = {".git", ".qa", ".agents", ".codex", ".aws", "__pycache__"}
GENERATED_SUFFIXES = {".o", ".so", ".dll", ".dylib", ".a", ".pyc"}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_file(path, source):
    rel = path.relative_to(source)
    if any(p in GENERATED_PARTS or p.endswith(".Rcheck") for p in rel.parts):
        return False
    if rel.parts[0].startswith(".") and rel.parts[0] not in {
        ".github", ".gitignore", ".Rbuildignore"
    }:
        return False
    if rel.parts[0] in {"build", "dist"} or rel.parts[:2] == ("inst", "doc"):
        return False
    if path.name in {".Rhistory", ".RData", ".DS_Store", "symbols.rds"}:
        return False
    if path.suffix in GENERATED_SUFFIXES:
        return False
    if rel.parts[0] == "src" and path.name in {"Makevars", "Makevars.win"}:
        return False
    if path.is_symlink():
        raise ValueError("Source release must not contain symlinks: " + str(rel))
    return path.is_file()


def cran_file(rel):
    return (rel.parts[0] not in CRAN_EXCLUDED_TOP
            and not (len(rel.parts) > 1 and rel.parts[0] == "inst"
                     and rel.parts[1] in CRAN_EXCLUDED_INST))


def copy_file(source, target):
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    target.chmod(stat.S_IMODE(source.stat().st_mode))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--output", type=Path, required=True,
                        help="New output directory outside the source tree")
    parser.add_argument("--build-cran", action="store_true")
    parser.add_argument("--r", default="R", help="R executable used by --build-cran")
    args = parser.parse_args()
    source = args.source.resolve(strict=True)
    output = args.output.resolve()
    if source == output or source in output.parents:
        parser.error("The output directory must be outside the source tree.")
    if output.exists():
        parser.error("The output directory already exists; choose a new directory.")
    description = (source / "DESCRIPTION").read_text(encoding="utf-8")
    package = re.search(r"^Package:\s*(\S+)\s*$", description, re.MULTILINE)
    version_match = re.search(r"^Version:\s*(\S+)\s*$", description, re.MULTILINE)
    if not package or package.group(1) != "OECDdata" or not version_match:
        parser.error("The source directory must contain an OECDdata DESCRIPTION.")
    version = version_match.group(1)
    if not re.fullmatch(r"[0-9]+(?:[.-][0-9]+)+", version):
        parser.error("Unexpected version syntax in DESCRIPTION.")
    files = sorted(p for p in source.rglob("*") if source_file(p, source))
    cran = output / "cran" / "OECDdata"
    github = output / "github" / "OECDdata"
    for path in files:
        rel = path.relative_to(source)
        copy_file(path, github / rel)
        if cran_file(rel):
            copy_file(path, cran / rel)
    template = (source / "tools" / "cran-README.md").read_text(encoding="utf-8")
    (cran / "README.md").write_text(template.replace("@VERSION@", version), encoding="utf-8")
    shared = sorted(p.relative_to(cran) for p in cran.rglob("*")
                    if p.is_file() and p.relative_to(cran).as_posix() != "README.md")
    parity = {}
    for rel in shared:
        if (cran / rel).read_bytes() != (github / rel).read_bytes():
            raise RuntimeError("Variant mismatch: " + rel.as_posix())
        parity[rel.as_posix()] = digest(cran / rel)
    for required in ("DESCRIPTION", "NAMESPACE", "LICENSE", "src/oecd_xml.c",
                     "src/init.c", "src/Makevars.in", "configure", "configure.win",
                     "R/import.R", "R/xml.R", "tests/testthat.R"):
        if required not in parity:
            raise RuntimeError("Required package source is missing: " + required)
    archive = output / "github" / ("OECDdata_" + version + "_github.zip")
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted(github.rglob("*")):
            if path.is_file():
                z.write(path, "OECDdata/" + path.relative_to(github).as_posix())
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:
            raise RuntimeError("The GitHub archive failed its CRC check.")
    report = {"package": "OECDdata", "version": version,
              "shared_files_identical": True, "shared_file_count": len(shared),
              "shared_sha256": parity, "readme_differs": True,
              "github_archive_sha256": digest(archive), "cran_archive_built": False}
    if args.build_cran:
        log = output / "cran" / "R-CMD-build.log"
        with log.open("w", encoding="utf-8") as stream:
            result = subprocess.run([args.r, "CMD", "build", str(cran)],
                                    cwd=cran.parent, stdout=stream, stderr=subprocess.STDOUT)
        if result.returncode:
            raise RuntimeError("R CMD build failed; inspect " + str(log))
        tarball = cran.parent / ("OECDdata_" + version + ".tar.gz")
        with tarfile.open(tarball, "r:gz") as tar:
            members = {(m.name[len("OECDdata/"):] if m.name.startswith("OECDdata/") else m.name): m
                       for m in tar.getmembers() if m.isfile()}
            for rel in [p.relative_to(cran) for p in cran.rglob("*") if p.is_file()]:
                # R CMD build generates package metadata fields in DESCRIPTION.
                if rel.as_posix() == "DESCRIPTION":
                    continue
                member = members.get(rel.as_posix())
                if member is None or tar.extractfile(member).read() != (cran / rel).read_bytes():
                    raise RuntimeError("Built source archive mismatch: " + rel.as_posix())
            if any(not cran_file(Path(name)) for name in members):
                raise RuntimeError("A GitHub-only file entered the CRAN archive.")
        report.update(cran_archive_built=True, cran_archive_sha256=digest(tarball),
                      built_archive_shared_files_verified=True)
    (output / "VARIANT_PARITY.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Identical shared source files:", len(shared))
    print("CRAN source tree:", cran)
    if args.build_cran:
        print("CRAN archive:", tarball)
    print("Full GitHub archive:", archive)
    print("Parity and checksums:", output / "VARIANT_PARITY.json")


if __name__ == "__main__":
    main()
