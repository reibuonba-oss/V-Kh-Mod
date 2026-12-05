# Dave the Diver — Vietnamese localization workspace

This is an isolated work area on the `dave-the-diver-vietnamese` branch. The repository's `main` branch and its existing mod branches are not modified.

## Verified source files

- Unity Addressables catalog: `catalog.json`
- Source text bundle: `64d2459d60235611d7415e00bc4f7ef3.bundle`
- UnityFS header reports engine version: `6000.0.52f1`
- Source bundle SHA-256: `14eee61d8b10c7a131790ead0c89ef4d4b1f8c15c06f62b37be00830c49b07ba`

## Translation table snapshot

The locally prepared final CSV contains 5,209 rows and 5,209 unique IDs. It has 5,203 non-empty Vietnamese cells and 6 blank technical ID-reference rows that must remain unchanged.

Two local snapshots are available:

- Original translation CSV SHA-256: `6acec1b3ff34c7be15f2c9e838c2f15ae0a3e3c00df9c60c816463fa87fabd46`
- Normalized and validated CSV SHA-256: `0269632a616ecdb9f409ba7c27090bdebe7dc15e0ab49cb3deaa98fa5040ee93`

The normalized snapshot converts physical cell line breaks back to the escaped `\\n` / `\\r` representation used by the extracted source. This affected 930 rows. The validated CSV is currently provided as a local download; it has not yet been committed to GitHub.

## Quality checks performed locally

The normalized CSV passed:

- 5,209 rows and 5,209 unique, non-empty IDs.
- 0 unbalanced paired rich-text tags (`size`, `color`, `i`, `b`, `u`, `s`).
- 0 escaped newline representation mismatches.
- 0 placeholder mismatches for the checked runtime tokens.
- 6 blank cells retained for technical ID references.

These checks validate CSV structure and selected formatting invariants; they do not prove every translation is editorially perfect.

## Repository automation

GitHub Actions validates the CSV when it is present at:

`DaveTheDiver/translation/DaveTheDiver_Vietnamese_Final_Validated.csv`

Tools:

- `tools/validate_translation.py` — validates IDs, paired tags, escaped line breaks and selected placeholders.
- `tools/normalize_newlines.py` — restores escaped newline markers in the Vietnamese column before validation.

## AssetBundle status — not yet installable

The CSV is extracted text, not an AssetBundle. Do not rename it to `.bundle` or overwrite the game's original files with it.

A real installable mod still requires a tested method to reinject the edited TextAsset into the source Addressables bundle, preserve the catalog and bundle dependencies, provide a Vietnamese-capable font/fallback, and verify the result in the target Windows game. No rebuilt AssetBundle has been produced or tested yet.

Unity's official documentation confirms that AssetBundles are platform-specific and are built through the Unity Editor build pipeline; a Windows bundle must be produced for the Windows Standalone target. See:
- https://docs.unity.com/en-us/engine/6000.0/script-reference/unityeditor/buildpipeline/buildassetbundles
- https://docs.unity.com/en-us/engine/6000.0/manual/building-and-publishing/build-command-line

Always back up the original game files before testing any mod.
