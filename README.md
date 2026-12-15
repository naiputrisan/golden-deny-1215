# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![make.fun · u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/naiputrisan/golden-deny-1215/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/naiputrisan/golden-deny-1215/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

Entry for the make.fun bounty: https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f

A pure-stdlib Python program (`main.py`, no dependencies) that draws one
1024x1024 editorial cartoon to `/output/entry.png`: a golden retriever
planted proudly in the middle of an exploded sofa cushion, white fluff
everywhere, wearing the unshakeable calm of a dog who is certain nothing
happened. Caption: "IT WAS LIKE THAT WHEN I GOT HERE."

The scene is built from layered vector-style shapes rasterised by hand
(ellipses, polygons, thick polylines, cloud-cluster fluff puffs) with a
tiny built-in bitmap font for the caption, then encoded as a PNG with
`zlib`/`struct` — nothing outside the standard library. The burst mustard
cushion flaps open either side of the dog, stuffing drifts across the sofa,
rug and air, and a tell-tale tuft sits on his head and nose while his
half-lidded eyes slide away from the evidence.

Run it with:

```sh
python3 main.py
```

Locally, if `/output` is not writable, it falls back to `./output/entry.png`.
