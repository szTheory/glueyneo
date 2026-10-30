reviewed_commit: da01667821e9249a19abb586b7264e0d6faa4f8f
base_commit: f3806e7b907908fcaf82382a959c72030d110ffc
verdict: SECURED
threats_open: 0
reviewed: 2026-10-29T20:41:25Z

# Phase 07-08 CMake compiler-identity fix security review

This was a fresh read-only recovery review of the single-path fix candidate
after the previous release-source PRs had merged. It did not establish CI,
merge, or publication status for this fix.

The change reads compiler ID and version from CMake's generated compiler file
for the offline source build and both installed static/shared consumer builds.
It preserves the existing download manifest/hash checks, required case
membership, and receipt schema. Missing or incomplete generated metadata still
fails the consumer run.

An initial observation noted that the shared parser uses first-match behavior
for duplicate assignments. After reassessing the trust boundary, I found no
accepted external input that can change the metadata independently of the
trusted source and runner: the file is emitted by CMake during a fresh build
after the downloaded archive has passed its trusted manifest and source
identity checks. Duplicate-assignment rejection remains optional hardening,
not a blocking threat under this contract. This report does not claim that the
parser rejects every contradictory generated metadata file.

The inspected change adds no external authority, downloaded-code execution
path, credential handling, or personal path. T-07-25 and T-07-26 remain secured
within this scoped correction.

_Reviewer: gsd-security-auditor (independent recovery review)_
