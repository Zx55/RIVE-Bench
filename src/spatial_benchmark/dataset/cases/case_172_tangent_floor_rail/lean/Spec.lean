import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["orientation", "socketX", "socketY", "loXA", "hiXA", "loYA", "hiYA", "loXB", "hiXB", "loYB", "hiYB", "loXC", "hiXC", "loYC", "hiYC", "loXD", "hiXD", "loYD", "hiYD", "band"]

def accepts (s : List Int) (c : String) : Bool :=
  let q := fun k => (s[fields.idxOf k]! : Rat)
  let vertical := (q "orientation") = 1
  let u := q "socketX"
  let v := q "socketY"
  let center := (u*u+v*v)/(2*(if vertical then u else v))
  let x := if vertical then center else 0
  let y := if vertical then 0 else center
  let lx := q ("loX"++c)
  let rx := q ("hiX"++c)
  let ly := q ("loY"++c)
  let ry := q ("hiY"++c)
  let maxQ := fun (a b : Rat) => if a < b then b else a
  let mind := fun (p lo hi : Rat) => maxQ 0 (maxQ (lo-p) (p-hi))
  let maxd := fun (p lo hi : Rat) => maxQ (maxQ (hi-p) (p-hi)) (maxQ (lo-p) (p-lo))
  let d0 := (mind x lx rx)*(mind x lx rx) + (mind y ly ry)*(mind y ly ry)
  let d1 := (maxd x lx rx)*(maxd x lx rx) + (maxd y ly ry)*(maxd y ly ry)
  let rin := center-q "band"/4
  let rout := center+q "band"/4
  decide (0 < rin ∧ (d1 < rin*rin ∨ rout*rout < d0))

def verdicts (s : List Int) : List Int :=
  ["A", "C", "B", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
