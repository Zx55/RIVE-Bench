import Spec

open SpatialProofs

namespace Entryway

/-- Consume the ordered windows until their union covers the integer depth interval. -/
def depthCover (low high : Int) : List Opening → Bool
  | [] => decide (high < low)
  | w :: ws => decide (w.depth.lo ≤ low) &&
      if high ≤ w.depth.hi then true else depthCover (w.depth.hi + 1) high ws

private theorem findWindow (windows : List Opening) (low high y : Int)
    (cover : depthCover low high windows = true) (near : low ≤ y) (far : y ≤ high) :
    ∃ w ∈ windows, w.depth.Contains y := by
  induction windows generalizing low with
  | nil =>
    have unreachable : high < low := of_decide_eq_true cover
    omega
  | cons w rest ih =>
    simp only [depthCover, Bool.and_eq_true, decide_eq_true_eq] at cover
    by_cases inside : y ≤ w.depth.hi
    · exact ⟨w, by simp, Int.le_trans cover.1 near, inside⟩
    · have beyond : ¬ high ≤ w.depth.hi := by omega
      have more : depthCover (w.depth.hi + 1) high rest = true := by
        simpa only [beyond, if_false] using cover.2
      obtain ⟨window, member, spans⟩ := ih (w.depth.hi + 1) more (by omega)
      exact ⟨window, List.mem_cons_of_mem w member, spans⟩

theorem clearFromWindows {windows : List Opening} {eyeBox targetBox : PointBox}
    {low high : Int} {eye target : Point}
    (eyeSeen : eyeBox.Contains eye) (targetSeen : targetBox.Contains target)
    (eyeInRange : low ≤ eyeBox.y.lo) (targetInRange : targetBox.y.hi ≤ high)
    (cover : depthCover low high windows = true)
    (corners : windows.all (fun w => windowCorners w eyeBox targetBox) = true) :
    clearRoute windows eye target := by
  intro y near far
  have lb : low ≤ eye.y := Int.le_trans eyeInRange eyeSeen.2.1.1
  have ub : target.y ≤ high := Int.le_trans targetSeen.2.1.2 targetInRange
  obtain ⟨w, member, inside⟩ := findWindow windows low high y cover
    (Int.le_trans lb near) (Int.le_trans far ub)
  exact ⟨w, member, inside, checkedWindow eyeSeen targetSeen
    (List.all_eq_true.mp corners w member) y inside⟩

theorem wallFromWindow {wall : Opening} {eyeBox targetBox : PointBox}
    {eye target : Point}
    (eyeSeen : eyeBox.Contains eye) (targetSeen : targetBox.Contains target)
    (before : eyeBox.y.hi < wall.depth.lo) (after : wall.depth.hi < targetBox.y.lo)
    (corners : windowCorners wall eyeBox targetBox = true)
    (plane : Int) (inside : wall.depth.Contains plane) :
    eye.y < plane ∧ plane < target.y ∧
      atPlane wall.horizontal eye.x target.x eye.y target.y plane ∧
      atPlane wall.vertical eye.z target.z eye.y target.y plane :=
  ⟨Int.lt_of_le_of_lt eyeSeen.2.1.2 (Int.lt_of_lt_of_le before inside.1),
    Int.lt_of_le_of_lt inside.2 (Int.lt_of_lt_of_le after targetSeen.2.1.1),
    checkedWindow eyeSeen targetSeen corners plane inside⟩

theorem rejectsWallHit {world : World} {wall : Opening} {opening : Interval}
    (apart : wall.horizontal.hi ≤ opening.lo)
    (openBand : atPlane opening world.1.x world.2.x world.1.y world.2.y 0) :
    ¬ wallHit wall world := by
  intro hit
  exact disjointAtPlane apart (Int.lt_trans hit.1 hit.2.1) hit.2.2.1 openBand

theorem rejectsInteriorFromClear {world : World} {windows : List Opening} {wall : Opening}
    (visible : clear windows wall world) : ¬ possibleInteriorBlock windows wall world :=
  fun obstruction => obstruction.2 visible

theorem rejectsClearFromWall {world : World} {windows : List Opening} {wall : Opening}
    (hit : wallHit wall world) : ¬ clear windows wall world :=
  fun visible => visible.2 hit

theorem rejectsInteriorFromWall {world : World} {windows : List Opening} {wall : Opening}
    (hit : wallHit wall world) : ¬ possibleInteriorBlock windows wall world :=
  fun obstruction => obstruction.1 hit

end Entryway
