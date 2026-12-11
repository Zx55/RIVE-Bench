import Spec

namespace ArcadeFountain

theorem sqMono {a b : Nat} (order : a ≤ b) : sq a ≤ sq b :=
  Nat.mul_le_mul order order

theorem lowerLegBound {e : LegBox} {l : Leg} (h : agrees e l) : e.lo ≤ l.floorLength := by
  obtain ⟨dx,_,dy,_,shape,metric⟩ := h
  have x := sqMono dx
  have y := sqMono dy
  by_cases order : e.lo ≤ l.floorLength
  · exact order
  · have cross := sqMono (show l.floorLength+1 ≤ e.lo by omega)
    have low := shape.1
    have m := metric.2
    omega

theorem upperLegBound {e : LegBox} {l : Leg} (h : agrees e l) : l.floorLength ≤ e.hi := by
  obtain ⟨_,dx,_,dy,shape,metric⟩ := h
  have x := sqMono dx
  have y := sqMono dy
  by_cases order : l.floorLength ≤ e.hi
  · exact order
  · have cross := sqMono (show e.hi+1 ≤ l.floorLength by omega)
    have high := shape.2
    have m := metric.1
    omega

theorem sumBounds {es : List LegBox} {ls : List Leg} (h : agreesAll es ls) :
    (es.map LegBox.lo).sum ≤ (ls.map Leg.floorLength).sum ∧
    (ls.map Leg.floorLength).sum ≤ (es.map LegBox.hi).sum := by
  induction es generalizing ls with
  | nil =>
    cases ls with
    | nil => simp
    | cons l tail => exact False.elim h
  | cons e tail ih =>
    cases ls with
    | nil => exact False.elim h
    | cons l rest =>
      obtain ⟨edge, remaining⟩ := h
      have low := lowerLegBound edge
      have high := upperLegBound edge
      have more := ih remaining
      simp only [List.map_cons, List.sum_cons]
      exact ⟨by omega, by omega⟩

theorem sameDeparture (e : Evidence) (w : World) (h : Admits e w) :
    departure w.stripeHigh w.lowerExitEast = departure e.stripeHigh e.lowerExitEast := by
  rw [h.1, h.2.1]

theorem matchesDistance (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (faster : outruns e choice) :
    lengthToRim w choice < lengthToRim w (peer choice) := by
  have short := (sumBounds (h.2.2 choice)).2
  have long := (sumBounds (h.2.2 (peer choice))).1
  unfold outruns upper lower at faster
  unfold lengthToRim rawLength
  omega

theorem best (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (start : isEast choice = departure e.stripeHigh e.lowerExitEast)
    (faster : outruns e choice) : shortest w choice :=
  ⟨start.trans (sameDeparture e w h).symm, matchesDistance e w choice h faster⟩

theorem wrongLanding (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (away : isEast choice ≠ departure e.stripeHigh e.lowerExitEast) : ¬ shortest w choice :=
  fun mis => away (mis.1.trans (sameDeparture e w h))

theorem slower (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (otherWins : outruns e (peer choice)) : ¬ shortest w choice := by
  intro mis
  have lost := matchesDistance e w (peer choice) h otherWins
  have reflex : peer (peer choice) = choice := by cases choice <;> rfl
  rw [reflex] at lost
  have wrong := mis.2
  omega

theorem commonCutback (first second radius : Int) :
    first-radius < second-radius ↔ first < second := by
  omega

end ArcadeFountain
