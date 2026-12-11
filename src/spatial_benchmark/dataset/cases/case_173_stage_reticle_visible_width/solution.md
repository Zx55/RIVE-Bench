# Stage reticle visible width

Normalize all horizontal edges to the reticle depth. Clip each projected banner at the window edges and deduct its overlap with the suspended panel. The nominal visible widths for banners I–IV are 10, 5.5, 17/3, and 12 against a 7.5-wide reticle.

The passing fixture labels are **I and IV**. The frozen option set is **CD**.

The raster check propagates the three plates' continuous pixel-reading intervals through projection, clipping and occlusion. This keeps the upper bounds for banners II and III below the reticle's lower bound and the lower bounds for I and IV above its upper bound. Lean checks the separated bounds for all four options in both scene states.
