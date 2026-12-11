import Std

namespace DoubleInspection

structure Bounds where
  lo : Int
  hi : Int
  deriving DecidableEq

structure GapBands where
  left : Bounds
  right : Bounds
  deriving DecidableEq

structure World where
  brass : Int
  blue : Int
  rail : Int
  slopePerThousand : Int
  south : List Bounds
  north : List Bounds

def firstRun (c brass : Int) : Int := brass - c
def secondRun (c brass blue : Int) : Int := firstRun c brass + brass - blue
def thirdRun (c brass blue rail : Int) : Int := secondRun c brass blue + rail - blue

def targetRowMilli (w : World) : Int := 1000 * 0 + w.slopePerThousand * thirdRun 1000 w.brass w.blue w.rail

theorem unfolded (c brass blue rail : Int) :
    thirdRun c brass blue rail = 2 * (brass - blue) + rail - c := by
  unfold thirdRun secondRun firstRun
  omega

theorem orderedForward (brass blue rail : Int)
    (h₁ : blue < 1000) (h₂ : 1000 < rail) (h₃ : rail < brass) :
    0 < firstRun 1000 brass ∧
      firstRun 1000 brass < secondRun 1000 brass blue ∧
      secondRun 1000 brass blue < thirdRun 1000 brass blue rail := by
  simp only [firstRun, secondRun, thirdRun]
  omega

-- A direction cosine reflection at either vertical x-plane negates x travel;
-- its y component is unchanged. Applying the same map twice gives +x again.
def reflectDirection (x y : Int) : Int × Int := (-x, y)

theorem directionAfterTwo (x y : Int) :
    reflectDirection (reflectDirection x y).1 (reflectDirection x y).2 = (x, y) := by
  simp [reflectDirection]

inductive Station where
  | a | b | c | d
  deriving DecidableEq, Repr

def stations : List Station := [.a, .b, .c, .d]

def foot (p : Station) : Int × Int :=
  match p with
  | .a => (1800, 1600)
  | .b => (4450, 1600)
  | .c => (1900, 5900)
  | .d => (4800, 5900)

def wallSection (w : World) (p : Station) : Int × List Bounds :=
  match p with
  | .a | .b => (2800, w.south)
  | .c | .d => (4650, w.north)

def mag (n : Int) : Int := Int.ofNat n.natAbs

def insideFace (w : World) (p : Station) (y : Int) (gap : Bounds) : Bool :=
  let eye := foot p
  let den := mag (targetRowMilli w - 1000 * eye.2)
  let num := eye.1 * den + (w.rail - eye.1) * mag (1000 * (y - eye.2))
  decide (gap.lo * den < num ∧ num < gap.hi * den)

def openRoute (w : World) (p : Station) : Bool :=
  let partition := wallSection w p
  partition.2.any fun gap => insideFace w p (partition.1 - 35) gap && insideFace w p (partition.1 + 35) gap

def answers (w : World) : List Station := stations.filter (openRoute w)

def fullyBetween (beam : Bounds) (gap : Bounds) : Prop := gap.lo < beam.lo ∧ beam.hi < gap.hi

theorem coveredByBand (beam : Bounds) (gap : Bounds) (reading : Bounds) (g : GapBands)
    (rayLo : reading.lo ≤ beam.lo) (rayHi : beam.hi ≤ reading.hi)
    (left : gap.lo ≤ g.left.hi) (right : g.right.lo ≤ gap.hi)
    (leftMargin : g.left.hi < reading.lo) (rightMargin : reading.hi < g.right.lo) :
    fullyBetween beam gap := by
  unfold fullyBetween
  omega

theorem blockedByBand (beam : Bounds) (gap : Bounds) (reading : Bounds) (g : GapBands)
    (rayLo : reading.lo ≤ beam.lo) (rayHi : beam.hi ≤ reading.hi)
    (left : g.left.lo ≤ gap.lo) (right : gap.hi ≤ g.right.hi)
    (ordered : beam.lo ≤ beam.hi) (miss : reading.hi < g.left.lo ∨ g.right.hi < reading.lo) :
    ¬ fullyBetween beam gap := by
  unfold fullyBetween
  omega

end DoubleInspection
