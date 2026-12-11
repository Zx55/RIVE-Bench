import Spec

namespace AwningChains

theorem sameTangent (side : Tangent) : vertical side side = -1 := by
  cases side <;> decide

theorem otherTangent {a b : Tangent} (opposite : a ≠ b) : vertical a b = 1 := by
  cases a <;> cases b <;> simp_all [vertical,signed]

theorem identifiesStripe (w : Rig) (obs : Seen mainSight w) : w.driven = .striped := by
  rcases obs with ⟨matching, _, plain, _, _, _⟩
  cases h : w.driven with
  | striped => rfl
  | plain =>
    simp [mainSight] at plain
    simp [mainSight,Rig.sleeve,h,plain] at matching

theorem identifiesPlain (w : Rig) (obs : Seen otherSight w) : w.driven = .plain := by
  rcases obs with ⟨matching, stripe, _, _, _, _⟩
  cases h : w.driven with
  | striped =>
    simp [otherSight] at stripe
    simp [otherSight,Rig.sleeve,h,stripe] at matching
  | plain => rfl

theorem stripedGoesUp (w : Rig) (obs : Seen mainSight w) :
    EdgeMotion w 0 ∧ ¬ EdgeMotion w 1 ∧ ¬ EdgeMotion w 2 ∧ ¬ EdgeMotion w 3 := by
  have strip := identifiesStripe w obs
  rcases obs with ⟨_, _, _, pull, stripe, _⟩
  simp [EdgeMotion,strip,mainSight] at pull stripe ⊢
  simp [Rig.wrap,vertical,signed,pull,stripe]

theorem plainGoesDown (w : Rig) (obs : Seen otherSight w) :
    ¬ EdgeMotion w 0 ∧ EdgeMotion w 1 ∧ ¬ EdgeMotion w 2 ∧ ¬ EdgeMotion w 3 := by
  have back := identifiesPlain w obs
  rcases obs with ⟨_, _, _, pull, _, plain⟩
  simp [EdgeMotion,back,otherSight] at pull plain ⊢
  simp [Rig.wrap,vertical,signed,pull,plain]

end AwningChains
