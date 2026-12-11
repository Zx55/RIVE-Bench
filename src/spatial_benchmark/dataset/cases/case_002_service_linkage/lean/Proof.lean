import Spec
import SpatialProofs

namespace ServiceLinkage

theorem fullTranslation (first last half cx : Int) (hl : first ≤ last)
    (hw : 0 ≤ half) :
    (∃ t : Int, first ≤ t ∧ t ≤ last ∧ t-half ≤ cx ∧ cx ≤ t+half) ↔
      first-half ≤ cx ∧ cx ≤ last+half := by
  constructor
  · rintro ⟨t, h₀, h₁, a, b⟩
    omega
  · intro h
    by_cases h₀ : cx < first
    · exact ⟨first, by omega, by omega, by omega, by omega⟩
    · by_cases h₁ : last < cx
      · exact ⟨last, by omega, by omega, by omega, by omega⟩
      · exact ⟨cx, by omega, by omega, by omega, by omega⟩

theorem sqNeg (x : Int) : sq (-x) = sq x := Int.neg_mul_neg x x

theorem nonnegativeSquare (x : Int) : 0 ≤ sq x := by
  by_cases h : 0 ≤ x
  · exact Int.mul_nonneg h h
  · have n : 0 ≤ -x := by omega
    simpa only [sqNeg] using (show 0 ≤ sq (-x) from Int.mul_nonneg n n)

theorem largerSquare {x r : Int} (hr : 0 ≤ r) (h : r < x) : sq r < sq x := by
  unfold sq
  exact Int.mul_self_lt_mul_self hr h

theorem soundHit {e : Evidence} {w : Rig} {p : Choice} {dx dy : Int}
    (seen : Admissible e w) (cert : HitCert e p dx dy) : Contact w p := by
  obtain ⟨⟨xx0, xx1, yy0, yy1⟩, obs⟩ := seen
  obtain ⟨⟨xl,xu⟩,⟨yl,yu⟩,⟨rl,ru⟩, nonnegative⟩ := obs p
  obtain ⟨left, right, bottom, top, nonnegativeBound, disk⟩ := cert
  unfold Encloses at xx0 xx1 yy0 yy1
  refine ⟨(w.puck p).x+dx, (w.puck p).y+dy, ⟨?_, ?_, ?_, ?_⟩, ?_⟩
  · omega
  · omega
  · omega
  · omega
  · have first : (w.puck p).x + dx - (w.puck p).x = dx := by omega
    have second : (w.puck p).y + dy - (w.puck p).y = dy := by omega
    rw [first, second]
    exact Int.le_trans disk (Int.mul_self_le_mul_self nonnegativeBound rl)

theorem soundMiss {e : Evidence} {w : Rig} {p : Choice}
    (seen : Admissible e w) (cert : MissCert e p) : ¬ Contact w p := by
  obtain ⟨⟨xx0, xx1, yy0, yy1⟩, obs⟩ := seen
  obtain ⟨⟨xl,xu⟩,⟨yl,yu⟩,⟨rl,ru⟩, nonnegative⟩ := obs p
  unfold Encloses at xx0 xx1 yy0 yy1
  rintro ⟨x,y,⟨loX,hiX,loY,hiY⟩,circle⟩
  have xNonnegative := nonnegativeSquare (x-(w.puck p).x)
  have yNonnegative := nonnegativeSquare (y-(w.puck p).y)
  rcases cert with left | right | below | above
  · have h : (w.puck p).r < x-(w.puck p).x := by omega
    have im := largerSquare nonnegative h
    omega
  · have h : (w.puck p).r < -(x-(w.puck p).x) := by omega
    have im := largerSquare nonnegative h
    rw [sqNeg] at im
    omega
  · have h : (w.puck p).r < y-(w.puck p).y := by omega
    have im := largerSquare nonnegative h
    omega
  · have h : (w.puck p).r < -(y-(w.puck p).y) := by omega
    have im := largerSquare nonnegative h
    rw [sqNeg] at im
    omega

end ServiceLinkage
