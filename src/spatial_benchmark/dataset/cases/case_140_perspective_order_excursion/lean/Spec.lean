import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def rmin (a b : Rat) : Rat := if a < b then a else b
def rmax (a b : Rat) : Rat := if a < b then b else a

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def excursion (s : List Int) (i : Nat) : Bool :=
  let x : Rat := s[i]!
  let ax : Rat := s[0]!
  let ay : Rat := s[1]!
  let bx : Rat := s[2]!
  let blueY : Rat := s[3]!
  let gx : Rat := s[4]!
  let gy : Rat := s[5]!
  let b := (ay*(bx-x)-blueY*(ax-x))/(bx-ax)
  let g := (ay*(gx-x)-gy*(ax-x))/(gx-ax)
  decide ((s[i+1]! : Rat) < rmin b g ∧ rmin b g < rmax b g ∧ rmax b g < (s[i+2]! : Rat))

def verdicts (s : List Int) : List Int :=
  [6,9,12,15].map fun i => if excursion s i then 1 else 0

def horizontal (s : List Int) (marker : Nat) (x y : Rat) : Rat :=
  ((s[marker+1]! : Rat) - y) / ((s[marker]! : Rat) - x)

def amberBetween (s : List Int) (x y : Rat) : Bool :=
  let a := horizontal s 0 x y
  let b := horizontal s 2 x y
  let g := horizontal s 4 x y
  decide (rmin b g < a ∧ a < rmax b g)

def endpointVerdicts (s : List Int) : List Int :=
  [6,9,12,15].map fun (i : Nat) =>
    let x : Rat := (s[i]! : Int)
    let start : Rat := (s[i+1]! : Int)
    let stop : Rat := (s[i+2]! : Int)
    if amberBetween s x start && amberBetween s x stop then 1 else 0

end Survey
