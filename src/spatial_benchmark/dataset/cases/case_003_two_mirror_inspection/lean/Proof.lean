import Spec
import SpatialProofs

namespace DoubleInspection

def shortRun (w : World) : Int := 2 * w.brass - w.rail - 1000

def diskRadiusMilli (w : World) : Int := 9 * thirdRun 1000 w.brass w.blue w.rail

def FiniteOrder (w : World) : Prop :=
  let m := firstRun 1000 w.brass
  let n := secondRun 1000 w.brass w.blue
  let t := thirdRun 1000 w.brass w.blue w.rail
  w.blue < 1000 ∧ 1000 < w.rail ∧ w.rail < w.brass ∧
  3250000 ≤ targetRowMilli w ∧ targetRowMilli w ≤ 4350000 ∧
  184 < w.slopePerThousand - 9 ∧ w.slopePerThousand + 9 < 305 ∧
  0 < m ∧ m < n ∧ n < t ∧
  326 * m < 184 * (n + w.brass - w.blue)

def RejectsShortPaths (w : World) : Prop :=
  let rad := diskRadiusMilli w
  let short := shortRun w
  let blade := short - 180
  0 < blade ∧
  322 * (w.rail - 1000) < 3250000 - rad ∧
  317 * short < 3250000 - rad ∧
  2945000 * short < (3250000 - rad) * blade ∧
  (4350000 + rad) * blade < 4600000 * short ∧
  rad * blade < 320000 * short ∧
  317 * blade < 2945000

instance (w : World) : Decidable (FiniteOrder w) := by
  unfold FiniteOrder
  infer_instance

instance (w : World) : Decidable (RejectsShortPaths w) := by
  unfold RejectsShortPaths
  infer_instance

structure ChartReading where
  fromRay : Bounds
  firstOpening : GapBands
  secondOpening : GapBands

structure SightSection where
  ray : Bounds
  first : Bounds
  second : Bounds

def SightSection.clears (s : SightSection) : Prop :=
  fullyBetween s.ray s.first ∨ fullyBetween s.ray s.second

def Encloses (observed actual : Bounds) : Prop :=
  observed.lo ≤ actual.lo ∧ actual.hi ≤ observed.hi

def Registered (obs : ChartReading) (actual : SightSection) : Prop :=
  Encloses obs.fromRay actual.ray ∧ actual.ray.lo ≤ actual.ray.hi ∧
  obs.firstOpening.left.lo ≤ actual.first.lo ∧ actual.first.lo ≤ obs.firstOpening.left.hi ∧
  obs.firstOpening.right.lo ≤ actual.first.hi ∧ actual.first.hi ≤ obs.firstOpening.right.hi ∧
  obs.secondOpening.left.lo ≤ actual.second.lo ∧ actual.second.lo ≤ obs.secondOpening.left.hi ∧
  obs.secondOpening.right.lo ≤ actual.second.hi ∧ actual.second.hi ≤ obs.secondOpening.right.hi

def Supports (obs : Bounds) (gap : GapBands) : Prop :=
  gap.left.hi < obs.lo ∧ obs.hi < gap.right.lo

def Excludes (obs : Bounds) (gap : GapBands) : Prop :=
  obs.hi < gap.left.lo ∨ gap.right.hi < obs.lo

instance (obs : Bounds) (gap : GapBands) : Decidable (Supports obs gap) := by
  unfold Supports
  infer_instance

instance (obs : Bounds) (gap : GapBands) : Decidable (Excludes obs gap) := by
  unfold Excludes
  infer_instance

theorem fitsFirst {obs : ChartReading} {s : SightSection}
    (h : Registered obs s) (inside : Supports obs.fromRay obs.firstOpening) :
    s.clears := by
  rcases h with ⟨⟨rayLo, rayHi⟩, _, _, firstLeftHi, firstRightLo, _, _, _, _, _⟩
  exact Or.inl (coveredByBand _ _ _ _ rayLo rayHi firstLeftHi firstRightLo inside.1 inside.2)

theorem fitsSecond {obs : ChartReading} {s : SightSection}
    (h : Registered obs s) (inside : Supports obs.fromRay obs.secondOpening) :
    s.clears := by
  rcases h with ⟨⟨rayLo, rayHi⟩, _, _, _, _, _, _, secondLeftHi, secondRightLo, _⟩
  exact Or.inr (coveredByBand _ _ _ _ rayLo rayHi secondLeftHi secondRightLo inside.1 inside.2)

theorem missesBoth {obs : ChartReading} {s : SightSection}
    (h : Registered obs s) (miss₁ : Excludes obs.fromRay obs.firstOpening)
    (miss₂ : Excludes obs.fromRay obs.secondOpening) : ¬ s.clears := by
  intro result
  rcases h with ⟨⟨rayLo, rayHi⟩, ordered, firstLeftLo, _, _, firstRightHi, secondLeftLo, _, _, secondRightHi⟩
  rcases result with first | second
  · exact blockedByBand _ _ _ _ rayLo rayHi firstLeftLo firstRightHi ordered miss₁ first
  · exact blockedByBand _ _ _ _ rayLo rayHi secondLeftLo secondRightHi ordered miss₂ second

theorem positiveProducts (slope run : Int) (s d : Bounds)
    (hs : s.lo ≤ slope ∧ slope ≤ s.hi) (hd : d.lo ≤ run ∧ run ≤ d.hi)
    (s0 : 0 ≤ s.lo) (d0 : 0 ≤ d.lo) :
    s.lo * d.lo ≤ slope * run ∧ slope * run ≤ s.hi * d.hi := by
  have sn : 0 ≤ slope := Int.le_trans s0 hs.1
  have dn : 0 ≤ run := Int.le_trans d0 hd.1
  have dh : 0 ≤ d.hi := Int.le_trans dn hd.2
  exact ⟨Int.le_trans (Int.mul_le_mul_of_nonneg_left hd.1 s0)
                     (Int.mul_le_mul_of_nonneg_right hs.1 dn),
         Int.le_trans (Int.mul_le_mul_of_nonneg_left hd.2 sn)
                     (Int.mul_le_mul_of_nonneg_right hs.2 dh)⟩

end DoubleInspection
