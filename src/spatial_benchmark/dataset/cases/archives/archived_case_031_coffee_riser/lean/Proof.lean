import Spec

namespace CoffeeRiser

theorem rightInset (w : World) (obs : Seen 335 w) : w.turned = false := by
  unfold Seen at obs
  have reading := obs.1
  cases h : w.turned
  · rfl
  · simp [near, insetMark, h] at reading

theorem leftInset (w : World) (obs : Seen (-335) w) : w.turned = true := by
  unfold Seen at obs
  have reading := obs.1
  cases h : w.turned
  · simp [near, insetMark, h] at reading
  · rfl

theorem patchLimits (turn : Fin 4) (longSide : 1170 ≤ widthOf turn) :
    turn = 0 ∨ turn = 2 := by
  have bound := turn.isLt
  have candidates : turn.val = 0 ∨ turn.val = 1 ∨ turn.val = 2 ∨ turn.val = 3 := by omega
  rcases candidates with h|h|h|h
  · exact Or.inl (Fin.ext h)
  · simp [widthOf,h] at longSide
  · exact Or.inr (Fin.ext h)
  · simp [widthOf,h] at longSide

theorem fromRight (w : World) (obs : Seen 335 w) :
    ¬ CapFits w 0 ∧ ¬ CapFits w 1 ∧ ¬ CapFits w 2 ∧ CapFits w 3 := by
  have direction := rightInset w obs
  rcases obs with ⟨_, panel, a, b, c, d⟩
  simp [reading,near,panelReading,capReadings,Cap.extents] at panel a b c d
  simp [CapFits,enclosed,restored,direction,Caps.at,Cap.extents]
  omega

theorem fromLeft (w : World) (obs : Seen (-335) w) :
    ¬ CapFits w 0 ∧ CapFits w 1 ∧ ¬ CapFits w 2 ∧ ¬ CapFits w 3 := by
  have direction := leftInset w obs
  rcases obs with ⟨_, panel, a, b, c, d⟩
  simp [reading,near,panelReading,capReadings,Cap.extents] at panel a b c d
  simp [CapFits,enclosed,restored,direction,Caps.at,Cap.extents,Rect.flip]
  omega

end CoffeeRiser
