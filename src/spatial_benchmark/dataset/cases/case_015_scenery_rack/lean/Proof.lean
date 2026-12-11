import Spec

namespace Scenery

open SpatialProofs (Interval)

theorem outerDepth (r : Rack) (allowed : Valid r) (f : Bool)
    (left : First r f) (right : Second r f) :
    r.blue - r.red = (if f then 2 else -2) := by
  rcases allowed with ⟨_, _, hr0, hr1, _, _, hb0, hb1, _, _, _⟩
  cases f <;> simp [First, Second] at left right ⊢ <;> omega

theorem boundDirection {b : Evidence} {w : SourceWorld}
    (h : Admissible b w) : socketAngle w = targetAngle b := by
  have fit := outerDepth w.rack h.valid b.frontToBack h.first h.second
  unfold socketAngle targetAngle
  rw [fit]
  cases b.frontToBack <;> decide

theorem clearWinner {b : Evidence} {w : SourceWorld} (h : Admissible b w)
    (p : Mark) (good : Close b p) (others : ∀ q, q ≠ p → Far b q) :
    SourceOption w p := by
  intro q different
  have closeBand := h.bands p
  have farBand := h.bands q
  have wrong := others q different
  have axis := boundDirection h
  unfold Interval.Contains at closeBand farBand
  unfold Close at good
  unfold Far at wrong
  unfold distance
  rw [axis]
  simp only [Int.max_def, Int.min_def]
  omega

theorem reject {w : SourceWorld} {p q : Mark} (winner : SourceOption w p)
    (different : q ≠ p) : ¬ SourceOption w q := by
  intro other
  have a := winner q different
  have b := other p (Ne.symm different)
  omega

end Scenery
