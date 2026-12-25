# Rendering and source map

## Render a new version

Use Python 3.11 and Blender 5.3.1. Install FFmpeg with libx264 on PATH for encoding. Run these commands from the repository root. Set the BLENDER environment variable to the Blender executable if it is outside PATH and the default Windows installation folder.

    python rebuild.py check
    python rebuild.py render --first 1 --last 1
    python rebuild.py render
    python rebuild.py encode

The first command checks the scene ranges, cameras, resolution and audio duration. The second renders one frame. The third renders the remaining frames using NVIDIA OptiX. Add --cpu to a render command for CPU rendering. The last command applies the original garden/encode.py finish filter and combines the images with bazaar/Full.wav. Output goes to new_render/Agra.mp4. Completed PNGs are reused. Move new_render aside before rerendering after changes. The encoder refuses to replace an existing MP4.

The helper was written for this export. It uses the saved 3D scenes and encodes a single sequence. The original edit joined previously encoded sections. Lighting, sampling and compression can vary on a new render. The included MP4 preserves the exact final cut.

## Where to find the original code

| Final frames | Scene | Main source |
| --- | --- | --- |
| 1–120 | Yamuna | yamuna, garden/prelude, short/package.py |
| 121–312 | Gate and garden | gateway, garden, short/gate.py |
| 313–480 | Portal and inscription | short/portal.py, arch.py, inscription.py |
| 481–516 | Turn | chamber/take.py, inside.py |
| 517–840 | Octagonal hall | chamber/hall.py, jewel.py |
| 841–912 | Departure | bazaar/shots.py |
| 913–984 | Terrace | bazaar/shots.py |
| 985–1200 | Bazaar | bazaar/street.py, stalls.py, crowd.py |
| 1201–1320 | City | bazaar/shots.py, caravan.py |

The work folder contains the early city build. Each soundlab folder holds audio work. The finish.py and package.py scripts in short, chamber and bazaar document the successive edits and Blender assembly. The original scripts include experiments, machine-specific paths and production automation. Some overwrite outputs, start playback or expect previous builds. Read them before running individually. They are preserved as written. Additional tools used in those scripts include NumPy, SciPy, OpenCV, Pillow, fontTools and uharfbuzz. The new helper does not require those packages.

Keep this as a personal project backup. Review third-party credits, asset terms and local paths before redistributing.
