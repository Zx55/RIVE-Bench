import Spec

namespace Partition

open SpatialProofs (Interval)

theorem noCommon {i j : Interval} {s x y : Int} (positive : 0 < s)
    (a : Between i s x) (b : Between j s y) (apart : Disjoint i j) : x ≠ y := by
  intro same
  rcases apart with left | right
  · have order := Int.mul_lt_mul_of_pos_right left positive
    omega
  · have order := Int.mul_lt_mul_of_pos_right right positive
    omega

theorem pairRead {b : Gaps Interval} {x : Gaps Int} {s : Int}
    (h : GapReads b s x) (i : Triple) :
    Between (b.pair i).1 s (x.pair i).1 ∧ Between (b.pair i).2 s (x.pair i).2 := by
  cases i
  · exact ⟨h.1, h.2.1⟩
  · exact ⟨h.2.1, h.2.2⟩

theorem registered {e : Evidence} {w : World} (h : Admissible e w)
    (excluded : ∀ i j, i ≠ e.frontAnchor ∨ j ≠ e.rearAnchor → Excluded e i j) :
    w.frontAnchor = e.frontAnchor ∧ w.rearAnchor = e.rearAnchor := by
  by_cases front : w.frontAnchor = e.frontAnchor
  · by_cases rear : w.rearAnchor = e.rearAnchor
    · exact ⟨front, rear⟩
    · exfalso
      rcases excluded _ _ (Or.inr rear) with noFirst | noSecond
      · exact noCommon h.gapScale (pairRead h.frontRead _).1 (pairRead h.rearRead _).2
          noFirst h.overlap.1
      · exact noCommon h.gapScale (pairRead h.frontRead _).2 (pairRead h.rearRead _).1
          noSecond h.overlap.2
  · exfalso
    rcases excluded _ _ (Or.inl front) with noFirst | noSecond
    · exact noCommon h.gapScale (pairRead h.frontRead _).1 (pairRead h.rearRead _).2
        noFirst h.overlap.1
    · exact noCommon h.gapScale (pairRead h.frontRead _).2 (pairRead h.rearRead _).1
        noSecond h.overlap.2

theorem boundsCompare {x a b : Interval} {s p q r : Int}
    (positive : 0 < s) (mark : Between x s p) (winner : Between a s q)
    (other : Between b s r) (separated : Dominates x a b) :
    distance p q < distance p r := by
  have first : (x.hi - a.lo) * s ≤ Upper x a * s :=
    Int.mul_le_mul_of_nonneg_right (Int.le_max_left _ _) (Int.le_of_lt positive)
  have second : (a.hi - x.lo) * s ≤ Upper x a * s :=
    Int.mul_le_mul_of_nonneg_right (Int.le_max_right _ _) (Int.le_of_lt positive)
  rw [Int.sub_mul] at first second
  have upper : distance p q ≤ Upper x a * s := by
    apply Int.max_le.mpr
    exact ⟨by omega, by omega⟩
  rcases separated with ahead | behind
  · have lo : Upper x a * s < (b.lo - x.hi) * s :=
      Int.mul_lt_mul_of_pos_right ahead positive
    rw [Int.sub_mul] at lo
    calc
      distance p q ≤ Upper x a * s := upper
      _ < r - p := by omega
      _ ≤ distance p r := Int.le_max_right _ _
  · have lo : Upper x a * s < (x.lo - b.hi) * s :=
      Int.mul_lt_mul_of_pos_right behind positive
    rw [Int.sub_mul] at lo
    calc
      distance p q ≤ Upper x a * s := upper
      _ < p - r := by omega
      _ ≤ distance p r := Int.le_max_left _ _

theorem sourceBest {e : Evidence} {w : World} (h : Admissible e w)
    (excluded : ∀ i j, i ≠ e.frontAnchor ∨ j ≠ e.rearAnchor → Excluded e i j)
    (p : Pick) (separated : ∀ q, q ≠ p → Dominates e.marker (e.plates.get p) (e.plates.get q)) :
    Nearest w.query p := by
  have read := h.localReads (registered h excluded)
  have getRead (q : Pick) : Between (e.plates.get q) w.xScale (w.query.plates.get q) := by
    cases q
    · exact read.2.1
    · exact read.2.2.1
    · exact read.2.2.2.1
    · exact read.2.2.2.2
  have beats (q : Pick) : Better w.query p q := by
    by_cases same : p = q
    · exact Or.inl same
    · exact Or.inr (boundsCompare h.xScale read.1 (getRead p) (getRead q)
        (separated q (Ne.symm same)))
  exact ⟨beats .a, beats .b, beats .c, beats .d⟩

theorem compareTo {w : Query} {p : Pick} (h : Nearest w p) (q : Pick) : Better w p q := by
  cases q
  · exact h.1
  · exact h.2.1
  · exact h.2.2.1
  · exact h.2.2.2

theorem notAlso {w : Query} {p q : Pick} (winner : Nearest w p) (other : q ≠ p) :
    ¬ Nearest w q := by
  intro second
  rcases compareTo winner q with same | good
  · exact other same.symm
  rcases compareTo second p with same | bad
  · exact other same
  omega

end Partition
