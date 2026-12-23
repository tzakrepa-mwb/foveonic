# Evidence for the Merrill Align layers and Defringe pull request

Pictures and measurements only. Nothing here belongs to the application.

The pictures are crops, enlarged four times, of photographs from the [example photographs](https://github.com/hank-bond/foveonic/releases/tag/example-photographs) of the Foveonic project, rendered with the options off and on. They keep the license of those photographs, [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/).

- `results/` holds the measured layer offsets and the measurements of the finished renders, one file for each photo, and `summary.txt`.
- `scripts/` holds the scripts that made them. `shift.py` measures how far red and blue sit from green along the radius. `fringe.py` measures the largest color difference across the average edge. `summary.py` collects both.
