# Book and series jackets

Use HTTP(S) jacket URLs. Download inspection copies outside the repository. Do not add jacket files to Git. Catalog jackets include fiction heroes, book tiles, and edition or version covers in the live index and the work YAML. The guard compares fields against the base, rather than editing or rejecting existing local covers. Each new display path must be a hotlink, even if the local file is already tracked. New image files must be registered genre portraits; `covers/`, work paths, and cover-named files cannot be used for new jacket binaries.

**Front selection:** When a suitable flat English-language front exists, do not choose a Swedish-language front over it. Prefer the English front in that comparison; this does not ban Swedish fronts when there is no suitable English front. Keep the work’s actual first-publication title, year and edition separately from the chosen jacket edition. This preference covers fiction heroes, book tiles and default cover selections. Curator instruction, 26 December 2026: phonemsg-01MAT3SMHQYHK6ABBM8J7K2017, clarified by phonemsg-01MAT3TH0SJ357EB6R49M410GM.

Before committing, run `./verify_local.sh origin/main` with an up-to-date tracking ref. The full check also enforces the separate taxonomy split and parity rules. To isolate the jacket check, run `./verify_local.sh --covers-only <base> [<candidate-commit>]`.

To publish a clean committed `main`, run `tools/publish_main.sh` with normal repository credentials. It resolves `origin/main` from the server, rejects divergence, runs the cover check on every outgoing commit and on the final tree, then runs the full existing gate before pushing the checked commit. It is an explicit publisher, not a Git hook; raw Git pushes do not run it. Do not use raw pushes for catalog releases. The guard checks URL form, not whether a remote host responds or returns the correct cover; visual checks still apply.

Run the disposable local regression fixtures with `python3 tools/tests/test_cover_hotlinks.py`.
