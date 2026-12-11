import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["sense", "whitePeriod", "greenPeriod", "wA", "gA", "wB", "gB", "wC", "gC", "wD", "gD", "loA", "hiA", "stopA", "loB", "hiB", "stopB", "loC", "hiC", "stopC", "loD", "hiD", "stopD"]

def accepts (s : List Int) (c : String) : Bool :=
  let p := fun k => s[fields.idxOf k]!
  let wp := p "whitePeriod"
  let gp := p "greenPeriod"
  let sign := p "sense"
  let w := 2*(p ("w"++c)*sign%wp)
  let g := p ("g"++c)*sign%gp
  let n := (List.range (Int.toNat (wp/gp))).filter (fun i =>
    let t := 2*(g+(Int.ofNat i)*gp)
    decide (0 < t ∧ p ("lo"++c)<t ∧ t<p ("hi"++c) ∧ t<w))
  decide (0 < w ∧ w < p ("stop"++c) ∧ n.length=1)

def verdicts (s : List Int) : List Int :=
  ["D", "A", "B", "C"].map (fun c => if accepts s c then 1 else 0)

end Survey
