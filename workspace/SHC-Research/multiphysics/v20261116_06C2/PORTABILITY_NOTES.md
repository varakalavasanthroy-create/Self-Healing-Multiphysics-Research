# Portable verification

The ZIP includes the new native RST, native deck, full logs, native integer-ID export, raw tables, frozen criteria, source snapshots and executable read-only replay/tests. Large DB/factorization/redundant copied original RST files are omitted with exact local paths,sizes,SHA256 in NATIVE_ARTIFACT_INDEX.json. Native reader scripts require the documented pre-existing dependencies. No dependencies were installed.

The clean-extraction and optional live-source verification run after sealing. Their exact outcomes and the final archive checksum are sidecars PORTABILITY_VERIFICATION.json, PORTABLE_CLEAN_REPLAY.log and PACKAGE_SHA256.json outside the archive, avoiding a self-referential ZIP checksum. A Windows replay is performed; POSIX is untested. Source integrity is not physical validation.
