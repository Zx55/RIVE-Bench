import Spec

namespace SlingCrate

theorem lowTipClears (w : World) (o : Option)
    (h : 0 < squaredReserve w (peg w o)) : outcome w o :=
  Or.inr h

theorem blockedTip (w : World) (o : Option)
    (h : verticalNumerator w (peg w o) < 0)
    (h' : squaredReserve w (peg w o) ≤ 0) : ¬ outcome w o := by
  intro result
  cases result <;> omega

end SlingCrate
