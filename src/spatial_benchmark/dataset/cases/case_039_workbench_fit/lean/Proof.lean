import Spec

open SpatialProofs

namespace WorkbenchFit

theorem openingFits {box bay : SizeBounds} {world : World}
    (seen : admissible box bay world)
    (width : box.width.hi < bay.width.lo)
    (height : box.height.hi < bay.height.lo) :
    world.1.width < world.2.width ∧ world.1.height < world.2.height :=
  ⟨strictlySeparated seen.1.1 seen.2.1 width,
    strictlySeparated seen.1.2.2 seen.2.2.2 height⟩

theorem rejectDepthOption {world : World} (fits : binFits world) : ¬ shortDepth world := by
  intro blocked
  exact (Int.not_le_of_gt fits.2.1) blocked.2.2

theorem acceptDepthOption {box bay : SizeBounds} {world : World}
    (seen : admissible box bay world)
    (opening : world.1.width < world.2.width ∧ world.1.height < world.2.height)
    (depth : bay.depth.hi < box.depth.lo) : shortDepth world :=
  ⟨opening.1, opening.2, Int.le_of_lt (strictlySeparated seen.2.2.1 seen.1.2.1 depth)⟩

end WorkbenchFit
