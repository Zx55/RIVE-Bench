import Spec

namespace RiverBoardwalk
open SpatialProofs

theorem clearFromBands (b : Cuts Interval) (v : Cuts Int) (fits : CutFits b v)
    (left : b.left.hi < b.minX.lo)
    (right : b.maxX.hi < b.right.lo)
    (down : b.floor.hi < b.minZ.lo)
    (up : b.maxZ.hi < b.top.lo)
    (later : b.farTop.hi < b.farZ.lo) : Clear v := by
  rcases fits with ⟨x0, x1, z0, z1, l, r, f, t, zLater, laterEdge⟩
  exact ⟨strictlySeparated l x0 left, strictlySeparated x1 r right,
    strictlySeparated f z0 down, strictlySeparated z1 t up,
    strictlySeparated laterEdge zLater later⟩

theorem blockedLeft (b : Cuts Interval) (v : Cuts Int) (fits : CutFits b v)
    (left : b.minX.hi < b.left.lo) : ¬ Clear v := by
  rcases fits with ⟨x0, _, _, _, l, _⟩
  intro hc
  have hl := hc.1
  have h := strictlySeparated x0 l left
  omega

theorem blockedRight (b : Cuts Interval) (v : Cuts Int) (fits : CutFits b v)
    (right : b.right.hi < b.maxX.lo) : ¬ Clear v := by
  rcases fits with ⟨_, x1, _, _, _, r, _⟩
  intro hc
  have hr := hc.2.1
  have h := strictlySeparated r x1 right
  omega

end RiverBoardwalk
