# Dave the Diver — Vietnamese localization workspace

This directory is an isolated work area for the Dave the Diver Vietnamese localization.
It lives on the `dave-the-diver-vietnamese` branch and does not modify the repository's `main` branch or the existing `kurumi-weapons-v1` branch.

## Current input snapshot

- Extracted text table: `DaveTheDiver_Vietnamese_Final.csv`
- CSV rows: 5,209
- Non-empty Vietnamese draft cells: 5,203
- Empty cells: 6 technical ID references that should remain unchanged
- CSV SHA-256: `6acec1b3ff34c7be15f2c9e838c2f15ae0a3e3c00df9c60c816463fa87fabd46`
- Source TextAsset bundle SHA-256: `14eee61d8b10c7a131790ead0c89ef4d4b1f8c15c06f62b37be00830c49b07ba`

The CSV and source bundle have not yet been committed to this repository. The CSV contains extracted text; it is not a Unity AssetBundle and must not be renamed to `.bundle`.

## What this workflow does

The GitHub Actions workflow validates CSV structure, ID uniqueness, missing translations and rich-text tag balance. It does **not** rebuild Unity AssetBundles.

## Requirements still needed for an installable mod

1. A reproducible extraction/reinjection method for the exact game build.
2. A compatible Unity 6000.0.52f1 AssetBundle build or patching toolchain.
3. Vietnamese-capable font assets and verified font fallback settings.
4. In-game validation on the target PC build.

Always back up the original game files before testing any mod.
