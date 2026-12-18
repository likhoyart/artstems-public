# art.stems

LIKHOY STEM Player GT01-F · Public edition 032.

## Current release

- [Public release 032](https://github.com/likhoyart/artstems-public/commit/2ea7a945cb127e946d6ee52d75f1234cae20f569) — model-first opening, interaction gating and 2× case-lighting transition.
- [Player source (031)](https://github.com/likhoyart/artstems-public/blob/2ea7a945cb127e946d6ee52d75f1234cae20f569/index.html) — retained as the reproducible build input.
- [Build script](https://github.com/likhoyart/artstems-public/blob/2ea7a945cb127e946d6ee52d75f1234cae20f569/build-library.py) — generates the release 032 player in `_site/index.html` and assembles the verified model asset. GitHub Pages publishes the generated `_site` directory.

## Original model for studio renders

Use the original GT01-F geometry and materials from the pinned release rather than recreating the model from reference images.

The model asset is stored in two parts:

- [speaker-case-9e229915bf.bin.part0](https://github.com/likhoyart/artstems-public/blob/2ea7a945cb127e946d6ee52d75f1234cae20f569/speaker-case-9e229915bf.bin.part0)
- [speaker-case-9e229915bf.bin.part1](https://github.com/likhoyart/artstems-public/blob/2ea7a945cb127e946d6ee52d75f1234cae20f569/speaker-case-9e229915bf.bin.part1)

Combine the parts in order from a checkout of the pinned release:

```sh
cat speaker-case-9e229915bf.bin.part0 speaker-case-9e229915bf.bin.part1 > speaker-case-9e229915bf.bin
shasum -a 256 speaker-case-9e229915bf.bin
```

Expected SHA-256: `9e229915bf2d22f1c0258da3cff207ba3ad5e513cc48b98f2727c0c9e446c3ca`.

Use the pinned player source as the reference for scene assembly, materials, lighting and audio-reactive components. Preserve the original geometry, proportions and component placement when producing studio imagery and motion tests. Camera and studio lighting may be adapted without altering the model.

© 2026 LIKHOY. All rights reserved in LIKHOY’s original player design, 3D artwork and code. Third-party components and media retain their respective copyrights and licenses. See [Third-party notices](THIRD-PARTY-NOTICES.txt).

[Designer’s website](https://likhoyart.ru/)
