import Spec

namespace GardenWalkAscent

open SpatialProofs

private theorem bandUp {x : Int} {b : Interval} (seen : b.Contains x) :
    up b.lo ≤ up x ∧ up x ≤ up b.hi := by
  obtain ⟨lo, hi⟩ := seen
  unfold up
  omega

private theorem runsBound {obs : Runs Interval} {runs : Runs Int} (seen : RunsSeen obs runs) :
    low obs ≤ ascent runs ∧ ascent runs ≤ high obs := by
  obtain ⟨a, b, c, d⟩ := seen
  have ⟨a0, a1⟩ := bandUp a
  have ⟨b0, b1⟩ := bandUp b
  have ⟨c0, c1⟩ := bandUp c
  have ⟨d0, d1⟩ := bandUp d
  unfold low high ascent
  omega

theorem preferFromBounds {e : Observation} {w : World} {a b : Route}
    (seen : Admits e w) (gap : Separated e a b) : less w a b := by
  have firstMax := (runsBound (seen.1 a)).2
  have lastMax := (runsBound (seen.2 a)).2
  have firstMin := (runsBound (seen.1 b)).1
  have lastMin := (runsBound (seen.2 b)).1
  unfold Separated at gap
  unfold less total
  omega

end GardenWalkAscent
