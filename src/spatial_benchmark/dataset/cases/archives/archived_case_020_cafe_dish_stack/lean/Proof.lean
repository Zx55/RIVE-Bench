import Spec

namespace CafeStack

open SpatialProofs

theorem nested {o : Observation} {w : World} {k : Site} (seen : Admits o w)
    (guard : ContainedBands o.feet (o.baskets k).slots) :
    (o.baskets k).floor.Contains (supportHeight w k) := by
  obtain ⟨fnl, fnh, ffl, ffh⟩ := seen.1
  obtain ⟨snl, snh, sfl, sfh⟩ := seen.2.1 k
  obtain ⟨nl, nh, fl, fh⟩ := guard
  unfold Interval.Contains at *
  have fit : Within w.feet (w.baskets k).slots := by
    constructor
    · omega
    constructor
    · omega
    constructor <;> omega
  unfold supportHeight
  rw [if_pos fit]
  exact (seen.2.2.2.2 k).2

theorem raised {o : Observation} {w : World} {k : Site} (seen : Admits o w)
    (guard : OutsideNear o.feet (o.baskets k).slots) :
    (o.baskets k).rim.Contains (supportHeight w k) := by
  obtain ⟨fnl, fnh, _, _⟩ := seen.1
  obtain ⟨snl, snh, _, _⟩ := seen.2.1 k
  unfold Interval.Contains at fnl fnh snl snh
  have ordered := guard.1
  have noFit : ¬ Within w.feet (w.baskets k).slots := by
    intro fit
    rcases guard.2 with left | right
    · have order := fit.1
      omega
    · have order := fit.2.1
      omega
  unfold supportHeight
  rw [if_neg noFit]
  exact (seen.2.2.2.2 k).1

theorem aboveFromBounds {o : Observation} {w : World} {k : Site} {b : Interval}
    (seen : Admits o w) (support : b.Contains (supportHeight w k))
    (guard : o.ledge.hi < b.lo + o.carrier.lo) : Overtops w k := by
  have height := seen.2.2.1.1
  have ledge := seen.2.2.2.1.2
  have lowest := support.1
  unfold Overtops
  omega

theorem belowFromBounds {o : Observation} {w : World} {k : Site} {b : Interval}
    (seen : Admits o w) (support : b.Contains (supportHeight w k))
    (guard : b.hi + o.carrier.hi < o.ledge.lo) : ¬ Overtops w k := by
  have height := seen.2.2.1.2
  have ledge := seen.2.2.2.1.1
  have highest := support.2
  unfold Overtops
  omega

end CafeStack
