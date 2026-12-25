# Agra 1653 · The Living City

![The Taj Mahal from the Yamuna, with a boat in the foreground](docs/riverfront.jpg)

**A Blender short film** &nbsp; · &nbsp; 55 seconds &nbsp; · &nbsp; 1920 × 1080 &nbsp; · &nbsp; 24 fps &nbsp; · &nbsp; Stereo

What would it feel like to stand on the riverbank just after the Taj Mahal was built? This film follows the water from the Yamuna to the garden pool, steps inside the marble chamber, then turns back toward the people and shops of Taj Ganj.

[**Watch the film**](outputs/Living%20City/Agra%201653%20-%20The%20Living%20City.mp4) &nbsp; / &nbsp; [**Explore the prompts**](docs/Prompts.html) &nbsp; / &nbsp; [**Read the reconstruction notes**](outputs/Living%20City/Reconstruction%20notes.txt)

## Open the project

1. Extract the ZIP to a short local path. If you cloned the repository, install Git LFS and run `git lfs pull` first.
2. Open [the master Blender file](outputs/Living%20City/Agra%201653%20-%20The%20Living%20City.blend) in Blender 5.3.1. Keep the MP4 next to it.
3. Press **Space** in **Watch film** for playback. Switch to the editing workspaces to explore the nine 3D scenes. Camera changes appear in a fresh render.
4. Open [docs/Prompts.html](docs/Prompts.html) locally in a browser for the illustrated prompt page. Its five scene links jump to the corresponding moments in the MP4.

## Five scenes, one morning

| Film still | Behind the shot |
| :--- | :--- |
| ![Yamuna](docs/scene-1.jpg) | **01 · The first crossing**<br>00:00 – 00:05<br><br>A boat crosses the reflection of the marble façade. The opening was originally planned for ten seconds. The final edit gives it five. |
| ![Garden](docs/scene-2.jpg) | **02 · Through the Great Gate**<br>00:05 – 00:13<br><br>The dark arch frames a second view of the Taj. The garden pool gives the camera a straight line to follow. |
| ![Portal](docs/scene-3.jpg) | **03 · Written in stone**<br>00:13 – 00:20<br><br>A cut brings the viewer to the south portal. The camera moves close enough to see the script and the flowers beside it. |
| ![Chamber](docs/scene-4.jpg) | **04 · Inside the octagon**<br>00:20 – 00:35<br><br>The viewpoint turns away from the inscription. The doorway opens onto a marble screen lit by the high windows of the chamber. |
| ![Taj Ganj](docs/scene-5.jpg) | **05 · The city beyond**<br>00:35 – 00:55<br><br>The route leads back across the terrace to the market. The final wide shot places the monument among the rooftops of Agra. |

## How the film was made

The production combined Blender Python scene building, Cycles rendering, a layered stereo sound mix and FFmpeg editing. Five story scenes use nine camera timelines. The first three scenes share a 20-second edit, followed by 15 seconds inside the mausoleum and 20 seconds on the return to the city.

[Rendering instructions and source map](BUILD.md) · [Rebuild script](rebuild.py) · [File checksums](MANIFEST.sha256)

## Historical context and credits

This is an artistic reconstruction. The [research notes](outputs/Living%20City/Reconstruction%20notes.txt) explain which details are documented and where the artists had to make choices. See also the [portrait credits](bazaar/portraits/CREDITS.md), [market audio credits](bazaar/Credits.txt) and [font licence](short/inscription_data/OFL.txt). Third-party assets retain their own terms.

## Git storage

The ZIP contains the actual media files. If starting a new Git repository, install Git LFS and run `git lfs install` before staging files. The included `.gitattributes` tracks the large binary formats. Keep the ZIP itself outside the repository.
