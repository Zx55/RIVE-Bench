import SpatialProofs
import Std.Internal.Rat

namespace Survey
open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def clearance (s : List Int) (i : Nat) : Rat :=
  let q (j : Nat) : Rat := (s[j]! : Rat) / 2
  let front := -q 0
  let v := q 1
  let lens := front * v / (front + v)
  let object := -q 2
  let focus := object * lens / (object - lens)
  let width := q 3 * focus / object
  let k := 4 + 3*i
  let near := focus - q k
  let far := q (k+1) - focus
  let edge := q (k+2) - width
  let travel := if near ≤ far then near else far
  if travel ≤ edge then travel else edge

def margin (s : List Int) (i : Nat) : Int :=
  let edge := clearance s i * 1000
  edge.num / Int.ofNat edge.den

def inUsefulFocus (s : List Int) (i : Nat) : Bool :=
  decide (0 < clearance s i)

def verdicts (s : List Int) : List Int :=
  [0,1,2,3].map fun i => if inUsefulFocus s i then 1 else 0

end Survey
