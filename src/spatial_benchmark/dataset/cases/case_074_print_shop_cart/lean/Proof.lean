import Spec

namespace PrintCart

open SpatialProofs

theorem orderRanks {w : World} {o : OrderWitness} (first : FirstPair w o) (second : SecondPair w o) :
    w.rank o.near = 0 ∧ w.rank o.middle = 1 ∧ w.rank o.far = 2 := by
  have nearBound := (w.rank o.near).isLt
  have middleBound := (w.rank o.middle).isLt
  have farBound := (w.rank o.far).isLt
  unfold FirstPair SecondPair at *
  constructor
  · apply Fin.ext
    change (w.rank o.near).val = 0
    omega
  constructor
  · apply Fin.ext
    change (w.rank o.middle).val = 1
    omega
  · apply Fin.ext
    change (w.rank o.far).val = 2
    omega

private theorem clearsLater {w : World} {bay : Bay}
    (body : (w.panel bay).x.hi < w.body.x.lo)
    (handle : w.handle.y.hi < (w.panel bay).y.lo) (reverse : shift w < 0) :
    ¬ HitsBay w bay := by
  intro hit
  rcases hit with h | h
  · have bad := h.1.1
    omega
  · have bad := h.2.1.2
    change (w.panel bay).y.lo < w.handle.y.hi + max 0 (shift w) at bad
    rw [Int.max_eq_left (Int.le_of_lt reverse)] at bad
    omega

theorem missesMiddle {w : World} (seen : SeenRun w) : ¬ HitsBay w 1 := by
  obtain ⟨_, body, _, reverse, handle, _, _, _, _, _, _⟩ := seen.1
  exact clearsLater body handle reverse

theorem missesFar {w : World} (seen : SeenRun w) : ¬ HitsBay w 2 := by
  obtain ⟨_, _, body, reverse, _, handle, _, _, _, _, _⟩ := seen.1
  exact clearsLater body handle reverse

theorem hitsNear {w : World} (seen : SeenRun w) : HitsBay w 0 := by
  obtain ⟨_, _, _, reverse, _, _, crossX, solid, ordered, enters, exits⟩ := seen.1
  right
  refine ⟨crossX, ⟨?_, ?_⟩, seen.2⟩
  · change w.handle.y.lo + min 0 (shift w) < (w.panel 0).y.hi
    rw [Int.min_eq_right (Int.le_of_lt reverse)]
    have lo := solid.1
    omega
  · change (w.panel 0).y.lo < w.handle.y.hi + max 0 (shift w)
    rw [Int.max_eq_left (Int.le_of_lt reverse)]
    have hi := solid.2
    omega

theorem sourceNear {w : World} {o : OrderWitness} (seen : Admits o w) : Hits w o.near := by
  unfold Hits
  rw [(orderRanks seen.1 seen.2.1).1]
  exact hitsNear seen.2.2

theorem sourceMiddle {w : World} {o : OrderWitness} (seen : Admits o w) : ¬ Hits w o.middle := by
  unfold Hits
  rw [(orderRanks seen.1 seen.2.1).2.1]
  exact missesMiddle seen.2.2

theorem sourceFar {w : World} {o : OrderWitness} (seen : Admits o w) : ¬ Hits w o.far := by
  unfold Hits
  rw [(orderRanks seen.1 seen.2.1).2.2]
  exact missesFar seen.2.2

end PrintCart
