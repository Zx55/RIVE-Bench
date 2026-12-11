import SpatialProofs

namespace RotaryGuards

structure TestBench where
  home : Int
  detents : List Int
  near : List (Int × Int)
  far : List (Int × Int)

def numerator (home turn : Int) : Int :=
  home * (1000000 - turn * turn) + 2000000 * turn

def denominator (home turn : Int) : Int :=
  1000000 - turn * turn - 2 * home * turn

/-- The calibrated outgoing ray and the new reflected ray share the hinge
    point. A mirror turn of tangent t changes the direction by twice its angle.
    y at downstream x is therefore x times the composed slope. -/
def yAt (home turn xMm : Int) : Int :=
  xMm * numerator home turn / (1000 * denominator home turn)

def openingMargin (lohi : Int × Int) (a b : Int) : Int :=
  min (min (a - lohi.1) (lohi.2 - a)) (min (b - lohi.1) (lohi.2 - b))

def guardMargin (ports : List (Int × Int)) (a b : Int) : Int :=
  max (openingMargin (ports[0]?.getD (0, 0)) a b)
      (openingMargin (ports[1]?.getD (0, 0)) a b)

def margin (b : TestBench) (stop : Nat) : Int :=
  let t := b.detents[stop]?.getD 0
  min (guardMargin b.near (yAt b.home t 3865) (yAt b.home t 4135))
      (guardMargin b.far (yAt b.home t 7865) (yAt b.home t 8135))

def decisionSet (b : TestBench) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin b i))

end RotaryGuards
