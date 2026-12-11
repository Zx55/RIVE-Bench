# 178 · Inspection slit and sliding trays

**Question.** Slide each lettered tray from START to STOP while looking through the fixed slit from the marked eye position. On which trays do both pin tips become visible at the same time? Select all that apply. One or more may be correct.

**Options.** A Tray A, B Tray B, C Tray C, D Tray D.

**Hidden state and query.** This time the observer and occluder stay put. Each rigid tray transports two marked tips at different depths, so one lateral displacement produces two different slit-plane shifts. In the shared floor frame, eye $(0,0)$, slit $x=2, 0<y<4$, near tip $x=4$, far tip $x=6$ and the guide adds $t$ to both $y$ coordinates. The starting $y$ pairs are A=(-3,5), B=(-7,7), C=(-1,3), D=(-11,-2), and the slide stops at $t=10$. Visible windows are A=(3,11) and (-5,7), B=(7,15) and (-7,5), C=(1,9) and (-3,9), D=(11,19) and (2,14). Clipping and intersecting the open windows gives **AC**. A and C fail a check of either extreme pose. B has two good individual views with disjoint time intervals, separated by two pitches. D's overlap starts a pitch after the stop. Moving only the stop to $t=2$ leaves a full pitch of C overlap and gives **C**.

**Views.** Image 1 exposes the eye projection and the two slit jambs in one registered transverse/longitudinal datum. Image 2 presents the four mounted rigid trays in a common keyed START fixture and shows both tip depths and transverse origins. Image 3 shows one captured slide direction and stop separation with the same scale. All considered targets, eye and aperture are at the same height, with the horizontal path physically constrained by rails. Extra view shows a similarly painted covered spare tray without a matching key.

**Lean route.** From known depth $D>0$ and slit bounds $ell,h$, bind $D t$ to the open interval $(ell x_i-Dy_i,h x_i-Dy_i)$ for each tip. A simultaneous positive interval exists iff the maximum of the two lower bounds and zero is strictly smaller than the minimum of the upper bounds and the travel stop. Source extraction reads distinct depth and transverse cells. The rational interval test supplies four verdicts and a tested alternative stop.
