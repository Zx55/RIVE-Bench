import Spec

namespace LaundrySweep

theorem squareMonotone {a b : Int} (nonnegative : 0 ≤ a) (ordered : a ≤ b) :
    a * a ≤ b * b := by
  have positiveB : 0 ≤ b := Int.le_trans nonnegative ordered
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ordered nonnegative)
    (Int.mul_le_mul_of_nonneg_left ordered positiveB)

theorem interiorFromBand {s : Source} {p : ObjectBand} {d : Door} {o : ObjectMark}
    (initial : d.beforeDiagonal = true) (length : inBand s.len d.length)
    (mark : marks p o) (inside : InteriorBand s p) : Inside d o := by
  rcases mark with ⟨⟨xl, xh⟩, ⟨yl, yh⟩, _⟩
  rcases inside with ⟨xp, xy, positiveLength, cap⟩
  have xPositive : 0 < o.x := by omega
  have yPositive : 0 < o.y := by omega
  have hxx := squareMonotone (Int.le_of_lt xPositive) xh
  have hyy := squareMonotone (Int.le_of_lt yPositive) yh
  have hlen := squareMonotone (Int.le_of_lt positiveLength) length.1
  unfold Inside
  unfold squared at cap ⊢
  exact ⟨initial, xPositive, by omega, by have := length.1; omega, by omega⟩

theorem eastFromBand {s : Source} {p : ObjectBand} {d : Door} {o : ObjectMark}
    (cap : inBand s.reach d.reachCap) (mark : marks p o) (clear : EastBand s p) :
    Outside d o := by
  left
  unfold EastClear EastBand at *
  have a := cap.2
  have b := mark.1.1
  have c := mark.2.2.2
  omega

theorem forwardFromBand {s : Source} {p : ObjectBand} {d : Door} {o : ObjectMark}
    (cap : inBand s.reach d.reachCap) (mark : marks p o) (clear : ForwardBand s p) :
    Outside d o := by
  right
  left
  unfold ForwardClear ForwardBand at *
  have a := cap.2
  have b := mark.2.1.1
  have c := mark.2.2.2
  omega

theorem westFromBand {s : Source} {p : ObjectBand} {d : Door} {o : ObjectMark}
    (cap : inBand s.west d.westCap) (mark : marks p o) (clear : WestBand s p) :
    Outside d o := by
  right
  right
  unfold WestClear WestBand at *
  have a := cap.2
  have b := mark.1.2
  have c := mark.2.2.2
  omega

theorem stoolOutcome {w : World} {h : Hits} (motion : Motion w h)
    (hamper : Outside w.door w.hamper)
    (stool : Inside w.door w.stool)
    (stand : Outside w.door w.stand) : Verdict h 1 :=
  ⟨motion.2.1.1 stool, motion.1.2 hamper, motion.2.2.2 stand⟩

theorem noOutcome {w : World} {h : Hits} (motion : Motion w h)
    (hamper : Outside w.door w.hamper)
    (stool : Outside w.door w.stool)
    (stand : Outside w.door w.stand) : Verdict h 3 :=
  ⟨motion.1.2 hamper, motion.2.1.2 stool, motion.2.2.2 stand⟩

theorem sourceStool {s : Source} {w : World} {h : Hits}
    (seen : Admits s w) (motion : Motion w h)
    (hamper : EastBand s s.hamper) (stool : InteriorBand s s.stool)
    (stand : WestBand s s.stand) : Verdict h 1 := by
  rcases seen with ⟨_, initial, length, reach, west, hamperMark, stoolMark, standMark⟩
  exact stoolOutcome motion (eastFromBand reach hamperMark hamper)
    (interiorFromBand initial length stoolMark stool) (westFromBand west standMark stand)

theorem sourceEmpty {s : Source} {w : World} {h : Hits}
    (seen : Admits s w) (motion : Motion w h)
    (hamper : EastBand s s.hamper) (stool : ForwardBand s s.stool)
    (stand : WestBand s s.stand) : Verdict h 3 := by
  rcases seen with ⟨_, _, _, reach, west, hamperMark, stoolMark, standMark⟩
  exact noOutcome motion (eastFromBand reach hamperMark hamper)
    (forwardFromBand reach stoolMark stool) (westFromBand west standMark stand)

end LaundrySweep
