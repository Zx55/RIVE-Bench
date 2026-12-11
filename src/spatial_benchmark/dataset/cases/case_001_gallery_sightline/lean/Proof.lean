import Spec

open SpatialProofs

namespace GallerySightline

theorem registeredSum {r : Registration} {p w n e t : Int}
    (hp : r.origin.Contains p) (hw : r.west.Contains w)
    (hn : r.north.Contains n) (he : r.east.Contains e)
    (ht : r.rear.Contains t) :
    r.total.Contains (p + w + n + e + t) := by
  rcases hp with ⟨p0, p1⟩
  rcases hw with ⟨w0, w1⟩
  rcases hn with ⟨n0, n1⟩
  rcases he with ⟨e0, e1⟩
  rcases ht with ⟨t0, t1⟩
  change r.origin.lo + r.west.lo + r.north.lo + r.east.lo + r.rear.lo ≤ _ ∧
    _ ≤ r.origin.hi + r.west.hi + r.north.hi + r.east.hi + r.rear.hi
  omega

theorem rejectAlias {total alias : Interval} {target : Int}
    (registration : total.Contains target) (candidate : alias.Contains target)
    (separate : total.hi < alias.lo ∨ alias.hi < total.lo) : False := by
  rcases registration with ⟨r0, r1⟩
  rcases candidate with ⟨c0, c1⟩
  omega

theorem clearFromCorners {opening : Opening} {eye target : Point}
    {eyeBox targetBox : PointBox}
    (observedEye : eyeBox.Contains eye) (observedTarget : targetBox.Contains target)
    (corners : windowCorners opening eyeBox targetBox = true) :
    FollowsRegion opening eye target :=
  fun d within => checkedWindow observedEye observedTarget corners d within

/-- Consume adjacent depth intervals until the entire integer survey domain is covered. -/
def covered (low high : Int) : List Opening → Bool
  | [] => decide (high < low)
  | region :: rest => decide (region.depth.lo ≤ low) &&
      if high ≤ region.depth.hi then true else covered (region.depth.hi + 1) high rest

private theorem sectionAt (sections : List Opening) (low high d : Int)
    (cover : covered low high sections = true) (lower : low ≤ d) (upper : d ≤ high) :
    ∃ region ∈ sections, region.depth.Contains d := by
  induction sections generalizing low with
  | nil =>
    have unreachable : high < low := of_decide_eq_true cover
    omega
  | cons region rest ih =>
    simp only [covered, Bool.and_eq_true, decide_eq_true_eq] at cover
    by_cases inside : d ≤ region.depth.hi
    · exact ⟨region, by simp, Int.le_trans cover.1 lower, inside⟩
    · have beyond : ¬ high ≤ region.depth.hi := by omega
      have more : covered (region.depth.hi + 1) high rest = true := by
        simpa only [beyond, if_false] using cover.2
      obtain ⟨w, member, spans⟩ := ih (region.depth.hi + 1) more (by omega)
      exact ⟨w, List.mem_cons_of_mem region member, spans⟩

theorem pathFromSurvey {sections : List Opening} {eye target : Point}
    {eyeBox targetBox : PointBox}
    (observedEye : eyeBox.Contains eye) (observedTarget : targetBox.Contains target)
    (coverage : covered eyeBox.y.lo targetBox.y.hi sections = true)
    (corners : sections.all (fun w => windowCorners w eyeBox targetBox) = true) :
    SurveyedPath sections eye target := by
  intro d lower upper
  obtain ⟨w, member, spans⟩ := sectionAt sections _ _ d coverage
    (Int.le_trans observedEye.2.1.1 lower) (Int.le_trans upper observedTarget.2.1.2)
  exact ⟨w, member, spans, checkedWindow observedEye observedTarget
    (List.all_eq_true.mp corners w member) d spans⟩

end GallerySightline
