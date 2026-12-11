import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["loA","hiA","depA","loB","hiB","depB","loC","hiC","depC","loD","hiD","depD","windowLo","windowHi","windowDep","reticle","panelLo","panelHi","panelDep"]

def accepts (s : List Int) (c : String) : Bool :=
  let q := fun k => (s[fields.idxOf k]! : Rat)
  let project := fun lo hi depth => (10*q lo/q depth,10*q hi/q depth)
  let (a,b) := project ("lo"++c) ("hi"++c) ("dep"++c)
  let (w,z) := project "windowLo" "windowHi" "windowDep"
  let (p,r) := project "panelLo" "panelHi" "panelDep"
  let maxQ := fun (x y : Rat) => if x < y then y else x
  let minQ := fun (x y : Rat) => if x < y then x else y
  let t := maxQ a w
  let u := minQ b z
  let full := maxQ 0 (u-t)
  let cut := maxQ 0 ((minQ r u)-(maxQ p t))
  decide (q "reticle" / 2 < full-cut)

def verdicts (s : List Int) : List Int :=
  ["C", "B", "A", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
