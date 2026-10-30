# Phase 05 historical helper provenance repair

The host discard repair changes the live test helper. Its separately copied
sample retains an immutable derivation at `a73a9f543d8743896a5e4b7d2b28d0189f3e94c8`,
as the fixture oracle documents. The existing validator incorrectly required
those historical origin blobs to equal the live helper. Updating the origin
record would erase provenance; the repair instead validates the two named
`sample_owned_helper.origin_sources` against their cited regular Git blobs.
All current source rows, including `sample_sources`, retain exact current-head
and cited-blob checks. Descendants, forged bytes/size, arbitrary paths and
unpinned unavailable history still reject. Existing exact-pin tolerance reports
unavailable historical bytes as unverified, never as current-byte evidence.

The source fixture regression first failed with the named historical origin
`does not match the checked-head path and bytes` error (1 test, exit 1); it
passes after repair, including forged digest, size, path and revision controls
and a strict-current-source control. All 49 `SquashMergeHistoryTest` methods
then passed in 44.907 seconds. Commands:

```sh
python3 -m unittest discover -s tests/tools -p test_verify_playable.py -k sample_helper_origin
python3 -m unittest discover -s tests/tools -p test_verify_playable.py -k SquashMergeHistoryTest
```

RED/GREEN and regression logs remain ignored under `build/phase05-resume-origin-*.log`.
No immutable origin record, sample file or release receipt was rewritten.
Final rights/source integration and independent repair review are recorded in
the resumption evidence; these unit results alone do not claim a repository
publication pass.
