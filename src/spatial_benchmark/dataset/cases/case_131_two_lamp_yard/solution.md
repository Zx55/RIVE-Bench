# Two-lamp yard solution

The shared lamp height comes from the section in Image 1. A four-unit post at x=6 casts a shadow to x=9. Extend the line from the shadow tip through the post top to the plumb line at x=0. The trial lamp height is 12, and the question fixes the same height for the second lamp. The separate gauge fixes the screen height at 2. Image 2 shows the uninstalled spare screen. Images 3 and 4 register the installed screen, lamp feet and mat corners.

For a mat corner at (x, y), the ray from a lamp at lateral coordinate L crosses the wall at x=20 and height 12(1−20/x). Its lateral position there is L + 20(y−L)/x. Check both signed screen bounds and the screen top. Multiplying the inequalities by x makes them affine over the mat, so corner checks cover the whole area.

B's far edge crosses at height 12/11, and all its lateral crossings fit both lamp shadows. C's nearest edge already crosses at height 12/5, above the screen. A clears the screen laterally from the first lamp and D clears it from the second lamp. The first lamp alone fully shades BD and the second alone fully shades AB. Their intersection gives **B**. A plan-only overlap gives **BC**. Keeping the other views fixed and moving the calibration shadow tip to x=14 lowers the lamp height to 7 and gives **BC** in the private control.
