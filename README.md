# OT&T Labs - VPM listing on GitHub

VRChat Package Manager listing with the Unity packages of OT&T Labs. All files come from the GitHub releases of the package repos.

**Page:** https://ot-t-labs.github.io/vpm/
**Listing for VCC:** `https://ot-t-labs.github.io/vpm/index.json`

| Package | Repo | Needs another listing |
|---|---|---|
| OTT UI Builder | [OTT-UI-Builder](https://github.com/OT-T-Labs/OTT-UI-Builder) | |
| ScribanGen | [ScribanGen](https://github.com/OT-T-Labs/ScribanGen) | |
| OTT Package Exporter | [ott-exporter](https://github.com/OT-T-Labs/ott-exporter) | |
| OTT Vertex Drive | [Vertex-Drive](https://github.com/OT-T-Labs/Vertex-Drive) | |
| World Tools | [world-tools](https://github.com/OT-T-Labs/world-tools) | VRC Light Volumes (`red.sim.lightvolumes`) |
| Editor Core | [editor-core](https://github.com/OT-T-Labs/editor-core) | |
| Avatar Optimizer | [avatar-optimizer](https://github.com/OT-T-Labs/avatar-optimizer) | |
| OTTLabs MCP | [OTTLabsMCP](https://github.com/OT-T-Labs/OTTLabsMCP) | |
| OTT Bottle Shader | [OTT-Bottleshader](https://github.com/OT-T-Labs/OTT-Bottleshader) | |
| Batik Plasma Shader | [Plastma-Batik-Shader-VRC](https://github.com/OT-T-Labs/Plastma-Batik-Shader-VRC) | AudioLink (`com.llealloo.audiolink`) |

UdonMQTT is in the [Eurofurence VR listing](https://eurofurence-vr.github.io/vpm/).

## How it works

`source.json` names the repos. `build.py` reads their releases and writes the listing (`index.json`); `.github/workflows/listing.yml` runs it every hour and publishes `site/` on GitHub Pages. A new release appears within the hour, or at once with **Actions > Publish listing > Run workflow**.

- Every release with a ZIP that has a `package.json` at its root is listed. The version must match the release tag (`v1.2.3`). Drafts and prereleases are left out. Deleting a release removes the version from the listing.
- When a repo cannot be read or a release is wrong, the run fails and the published listing stays as it is.

### Releasing a package

Push `main` and the version tag to the package's GitHub repo. Its `release.yml` calls `.github/workflows/release-package.yml` of this repo, which builds the ZIP and creates the release.

### Adding a package

1. Put the repo into `packages` in `source.json`.
2. Give it a `.github/workflows/release.yml` like the ones in the other package repos.

To build locally: `python build.py`, then serve `site/` with any web server.
