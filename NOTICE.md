# Work by others in this repository

[`LICENSE`](LICENSE) (MIT) covers the simulator in `sim/` and my changes to the firmware. It does not cover the work listed here.

## Mark W

The robot starts from Mark W's open-source hexapod: [Hexapod Robot](https://www.instructables.com/Hexapod-Robot/) on Instructables, with the printed parts on [Thingiverse](https://www.thingiverse.com/thing:3463845). The account on both sites is `markwtech`.

### Sketches, MIT License

- `firmware/legacy_ps2/legacy_ps2.ino` and `firmware/ps2_test/ps2_test.ino` are Mark W's two sketches. Apart from line endings they are identical to the files on the Instructables page.
- `firmware/hexapod_full/` is Mark W's main sketch with my changes.

The header of `legacy_ps2.ino` lists the sources Mark W used for the leg geometry and the gaits.

Both sketches are published there with this license file:

```text
Copyright (c) 2022 markwtech.com

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### Printed parts, Creative Commons BY-NC-SA

The Thingiverse page licenses the parts under [Creative Commons Attribution-NonCommercial-ShareAlike 3.0](https://creativecommons.org/licenses/by-nc-sa/3.0/) ([archived copy, September 2019](https://web.archive.org/web/20190917013634/https://www.thingiverse.com/thing:3463845)). You may share and adapt them if you credit Mark W, do not use them commercially, and keep the same license.

This applies to the 18 STL files in `hardware/cad/stl/` that are on Mark W's print list. The full-robot model, `Hexapod.f3z` and `hexapod_assembly.step` in `hardware/cad/assembly/`, is the same design, so treat it the same way.

The print list in `hardware/README.md` and `docs/printing_instructions.docx` repeats the one on the Instructables page, which is under [version 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) of the same license.

## The team's parts

The foot models with a sensor mount, the dome and the converter holder were added for this robot: 4 STL files, the files in `hardware/cad/sldprt/` and the leg assembly. They have no license of their own yet, and the MIT License here does not cover them.

## Photographs

The field photographs in `figures/` are courtesy of Fort Lewis College, used with permission.
