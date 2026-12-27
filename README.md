# Life Recorder

A wearable microphone pendant and a design for a personal memory app. The goal is to answer questions about conversations you chose to record and let you play the exact passage behind each answer.

![V4 pendant concept and open enclosure](output/v4/preview.png)

**Prototype status** — V4 includes an editable enclosure, STL files, product research and a software design. The firmware and phone app are planned. The enclosure has passed digital geometry checks only. Physical fit, battery operation and audio quality remain untested.

## From a voice note to a Codex task

The planned workflow turns selected moments into an editable coding brief. Review the wording, choose a project and ask Codex for a read-only plan. Link the result back to the source clips so decisions can be checked later.

- [Codex features and sample brief](output/v4/Software.md#05--codex-workflows)
- [Mac integration and permissions](output/v4/Software.md#06--codex-integration-design)
- [Implementation backlog and acceptance tests](output/v4/Software.md#07--implementation-backlog)

## Explore the project

- [Software architecture and build plan](output/v4/Software.md) covers phone recording, Bluetooth transport, multilingual transcription, retrieval and privacy.
- [Hardware and fit guide](output/v4/Hardware.md) covers the XIAO nRF52840 Sense, enclosure dimensions, assembly and test limits.
- [Front shell](output/v4/shell.stl) and [back cover](output/v4/lid.stl) are printable models in millimetres.
- [Interactive research document](output/v4/Life-Recorder.html) covers 68 feature groups across RayNeo iO, V3, V4 and X3 Pro. Download the raw HTML and open it locally to search and filter. The [inventory](output/v4/features.txt) and [sources](output/v4/sources.txt) are also available as text.

## Rebuild locally

Use Python 3.13 from the repository root. These commands regenerate the STL files, check simplified component clearance and rebuild the standalone HTML document.

```sh
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install numpy scipy trimesh manifold3d Markdown
cd output/v4
python model.py
python build.py
```

The [geometry report](output/v4/geometry-check.txt) lists the tested envelopes. To regenerate the optional preview, install Mitsuba 3, run `python render.py` on a system with a writable `/tmp`, then run `python build.py` again.

## First software milestone

Record a consented session on a phone, ask a question, play the supporting clip and verify that deleting the session removes its local search results. The first Codex handoff uses the phone recording before the pendant is connected.

This independent project has no affiliation with RayNeo.
