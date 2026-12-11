import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev Point := Int × Int
abbrev Interval := Rat × Rat
abbrev Slot := Int × Int

def sight (p t : Point) (x edge : Int) : Int :=
  (t.1-x)*p.2 + (x-p.1)*t.2 - (t.1-p.1)*edge

def awayFromEdge (window : Interval) (f g : Int) : Interval :=
  if f = g then
    if 0 < f then window else (0, -1)
  else if f < g then
    let a := mkRat (-f) (g-f).natAbs
    (if window.1 < a then a else window.1, window.2)
  else
    let b := mkRat f (f-g).natAbs
    (window.1, if b < window.2 then b else window.2)

def throughSlot (p q t : Point) (x : Int) (slot : Slot) (w : Interval) : Interval :=
  awayFromEdge (awayFromEdge w (sight p t x slot.1) (sight q t x slot.1))
    (-sight p t x slot.2) (-sight q t x slot.2)

def visibleThrough (p t : Point) (x : Int) (slot : Slot) : Bool :=
  decide (0 < sight p t x slot.1 ∧ sight p t x slot.2 < 0)

def oneWindow (s : List Int) (i : Nat) : Bool :=
  let t := (s[2]!, s[3]!)
  let p0 := (s[i]!, s[i+1]!)
  let p1 := (s[i+2]!, s[i+3]!)
  let p2 := (s[i+4]!, s[i+5]!)
  let near := (s[4]!, s[5]!)
  let far := [(s[6]!, s[7]!), (s[8]!, s[9]!)]
  let count (p q : Point) := (far.filter fun slot =>
    let w := throughSlot p q t s[1]! slot (throughSlot p q t s[0]! near (0,1))
    decide (w.1 < w.2)).length
  let connected := visibleThrough p1 t s[0]! near &&
    far.any (visibleThrough p1 t s[1]!)
  decide (count p0 p1 + count p1 p2 = (if connected then 2 else 1))

def verdicts (s : List Int) : List Int :=
  [10, 16, 22, 28].map fun i => if oneWindow s i then 1 else 0

end Survey
