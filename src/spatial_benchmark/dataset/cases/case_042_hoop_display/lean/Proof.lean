import Spec

namespace HoopDisplay

theorem stableInside (a : SpanBand) (b : Band) (d : Int) (v : Span)
    (p : Int) (value : Bool) (hd : 0 < d) (hv : a.fit d v) (hp : b.fit d p)
    (decided : constraint a b value) : inside v p = value := by
  rcases hv with ⟨⟨ll,lh⟩, ⟨hl,hh⟩⟩
  rcases hp with ⟨pl,ph⟩
  cases value
  · change b.hi < a.lo.lo ∨ a.hi.hi < b.lo at decided
    have h : ¬ (v.lo < p ∧ p < v.hi) := by
      rcases decided with l | r
      · have t := Int.mul_lt_mul_of_pos_right l hd
        omega
      · have t := Int.mul_lt_mul_of_pos_right r hd
        omega
    simp [inside,h]
  · change a.lo.hi < b.lo ∧ b.hi < a.hi.lo at decided
    have l := Int.mul_lt_mul_of_pos_right decided.1 hd
    have r := Int.mul_lt_mul_of_pos_right decided.2 hd
    have h : v.lo < p ∧ p < v.hi := by omega
    simp [inside,h]

theorem stableLink (h : BrassBand) (v : UprightBand) (d : Int) (a : Brass)
    (b : Upright) (s : Signs) (hd : 0 < d) (ha : h.fit d a) (hb : v.fit d b)
    (confirmed : Bounds h v s) : linked a b = s.verdict := by
  rcases hb with ⟨direction, offset, size, vertical⟩
  rcases ha with ⟨xFit, yFit, zFit⟩
  unfold Bounds at confirmed
  cases facing : v.alongX <;>
    simp only [facing, Bool.false_eq_true, if_true, if_false] at confirmed
  · have equal : b.alongX = false := direction.symm.trans facing
    have height := stableInside v.z h.z d b.z a.z s.height hd vertical zFit confirmed.1
    have level := stableInside h.x v.offset d a.x b.offset s.cross hd xFit offset confirmed.2.1
    have first := stableInside h.y v.extent.lo d a.y b.extent.lo s.first hd yFit size.1 confirmed.2.2.1
    have second := stableInside h.y v.extent.hi d a.y b.extent.hi s.second hd yFit size.2 confirmed.2.2.2
    simp [linked,pierce,crosswise,axial,equal,height,level,first,second,Signs.verdict]
  · have equal : b.alongX = true := direction.symm.trans facing
    have height := stableInside v.z h.z d b.z a.z s.height hd vertical zFit confirmed.1
    have level := stableInside h.y v.offset d a.y b.offset s.cross hd yFit offset confirmed.2.1
    have first := stableInside h.x v.extent.lo d a.x b.extent.lo s.first hd xFit size.1 confirmed.2.2.1
    have second := stableInside h.x v.extent.hi d a.x b.extent.hi s.second hd xFit size.2 confirmed.2.2.2
    simp [linked,pierce,crosswise,axial,equal,height,level,first,second,Signs.verdict]

theorem matchesAnswer (e : Evidence) (w : World) (i : Fin 4) (s : Signs)
    (fits : Admits e w) (confirmed : Bounds (chart e) (e.rings i) s) :
    linked (selected w) (w.rings i) = s.verdict := by
  have d : (chart e).fit w.den (selected w) := by
    rcases fits with ⟨_, m, lower, upper, _⟩
    unfold chart selected
    rw [m]
    split <;> assumption
  exact stableLink (chart e) (e.rings i) w.den (selected w) (w.rings i) s fits.1 d (fits.2.2.2.2 i) confirmed

theorem parityIsInterlacement (a b : Span)
    (positiveB : b.lo < b.hi)
    (_distinctLo : b.hi ≠ a.lo) (_distinctHi : b.lo ≠ a.hi)
    (sharedLeft : b.lo ≠ a.lo) (sharedRight : b.hi ≠ a.hi) :
    (inside a b.lo ^^ inside a b.hi) = true ↔ interlaces a b := by
  unfold inside interlaces
  by_cases h1 : a.lo < b.lo ∧ b.lo < a.hi <;>
    by_cases h2 : a.lo < b.hi ∧ b.hi < a.hi <;> simp [h1,h2] <;> omega

end HoopDisplay
