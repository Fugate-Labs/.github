# Fugate Labs organization profile

See [the public organization landing page](https://github.com/Fugate-Labs).

This profile builds on the animated SVG renderer in [Skye's personal profile](https://github.com/skyefugate/skyefugate).

- `profile/README.md` and `profile/assets/`: organization profile and generated graphics
- `.assets/`: dependency-free Python rendering, seasonal accents, and public-only telemetry
- `.github/workflows/`: automated refresh and offline validation

Run locally with Python 3.12+: `python3 -m unittest discover -s .assets`.

Refresh using live public GitHub data: `python3 .assets/build.py`.

Offline preview: `python3 .assets/build.py --fixture --output /tmp/fugate-labs-preview`.

No personal access tokens or private repository inventory are needed. The refresh workflow's built-in token is used only to commit generated public content.
