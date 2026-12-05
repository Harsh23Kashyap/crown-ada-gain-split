# Third-party notices

## Design reference: unslop

The website design was checked against unslop by Damir Sokolovsky (https://github.com/heydamir/unslop, https://heydamir.design/unslop), commit 620163e, licensed under Creative Commons Attribution 4.0 International (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/). It was used as a review checklist (website/UI-SPEC.md and website/UNSLOP_REVIEW.md); no code or text from it is copied into this package. Credit as its license asks: unslop by Damir Sokolovsky (@heydamir), CC BY 4.0.

## Build tools for the website

- Vite 7.3.8, MIT License. Build tool; the built script in website/dist includes Vite's small module-preload helper.
- esbuild 0.28.2, MIT License. Used by Vite during the build; not shipped.
- TypeScript 5.9.3, Apache License 2.0. Type checking only; not shipped.

Their license texts are in website/node_modules after `npm ci`.

## Python packages

Installed into environment/.venv from environment/uv.lock; not shipped in this repository.

- numpy 2.3.5, BSD License (package metadata: "Copyright (c) 2005-2025, NumPy Developers", classifier "OSI Approved :: BSD License"). Used by src/, scripts/ and validate/validate_extension.py.
- pytest 9.2.0, MIT License (package metadata License-Expression: MIT). Used by tests/ only.
- The lockfile also pins pytest's own dependencies (colorama, iniconfig, packaging, pluggy, pygments); their license texts are in environment/.venv after `uv sync --frozen`.

## Paper code consulted

- CROWN-Robustness-Certification (https://github.com/huanzhang12/CROWN-Robustness-Certification), commit c195bed8ce553b873cc3aedc6046238be9867c28, Apache License 2.0. Read for the adaptive ReLU lower bound and the radius search; not copied and not run. The bound code in src/ is a separate numpy implementation.

## Fonts

Galvji and PT Mono are named in the page's CSS as installed system fonts. No font files are included.
