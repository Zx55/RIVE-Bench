import Spec

namespace TubeInsertion

theorem overlapAxis (a b probe u v : Int) :
    0 ≤ axisMargin a b probe u v ↔
    min a b + min u v - 16 ≤ probe + 23 ∧
      probe - 23 ≤ max a b + max u v + 16 := by
  unfold axisMargin
  omega

theorem boxOverlap (p q obs u v : Point) :
    0 ≤ signedBox p q obs u v ↔
    0 ≤ axisMargin p.x q.x obs.x u.x v.x ∧
    0 ≤ axisMargin p.y q.y obs.y u.y v.y ∧
    0 ≤ axisMargin p.z q.z obs.z u.z v.z := by
  unfold signedBox
  omega

theorem guideOverlap (w : World) (probe : Point) :
    0 ≤ score w probe ↔
    0 ≤ scoreAt w probe ⟨0, 0, 0⟩ ⟨0, 0, -w.knee⟩ ∨
    0 ≤ scoreAt w probe ⟨0, 0, -w.knee⟩ ⟨w.slide, 0, -w.knee⟩ ∨
    0 ≤ scoreAt w probe ⟨w.slide, 0, -w.knee⟩ ⟨w.slide, 0, -w.drop⟩ := by
  simp only [score]
  omega

end TubeInsertion
