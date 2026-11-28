# Contributing to ground-truth

## How to Add or Edit an Entry

1. Fork this repository.
2. Go to `cities/<city>/shops/<neighbourhood>/`.
3. Add a file using [the template](templates/shop-entry.md), or edit one.
4. Commit with a clear message and open a pull request.

## What Belongs Here

Hardware and fabrication in Hong Kong and Shenzhen: Shops (one business) and Clusters (a street or building worth walking). A place may already be on a map; add what the pin does not tell you.

Not wanted: chain stores, tourist information, opinions without practical detail, advertising.

## Accuracy and Privacy

- **Recommended** means someone vouched for it. **Verified** means someone visited, on the date given.
- Mark anything you are not sure of as `[unverified]`.
- **Source** names the group or channel, or `User Contribution` when it is your own knowledge. Do not name or quote a person without their consent.

## Photos

Optional. Add only a photo you took, or have permission to share under CC BY 4.0.

1. Obscure every face. Keep the GPS position in the metadata and strip everything else. On macOS: `swift tools/blur_faces.swift original.jpg photos/<city>/<name>.jpg`. Elsewhere, do both with an image editor, then run `python3 tools/check_photo.py <file>`.
2. Open the result and check every face, including turned and distant ones. Cover a missed one by adding its box: `x,y,w,h` in pixels from the top left.
3. Add `**Photo:** photos/<city>/<name>.jpg` to the Entry.

The published file shows where it was taken, so check that you are happy to share that. Commit only the blurred copy: Git keeps every version. A maintainer reviews every pull request with a photo.

## Language and Style

English first, with Traditional Chinese for Hong Kong and Simplified Chinese for Shenzhen. Keep it practical and factual.

By contributing you agree to license your contribution under [CC BY 4.0](LICENSE).
