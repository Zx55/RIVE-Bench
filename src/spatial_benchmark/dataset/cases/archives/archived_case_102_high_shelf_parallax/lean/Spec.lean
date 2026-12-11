import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["m1","m2","m3","m4","nearX","nearY","farX","farY","screenY","lo","hi","offset"]

def pairs (c : String) : List String :=
  if c="A" then ["m2","m3"] else if c="B" then ["m1","m3"]
  else if c="C" then ["m3","m4"] else ["m1","m2"]

def accepts (s : List Int) (c : String) : Bool :=
  let q := fun k => (s[fields.idxOf k]! : Rat)
  let atMat := fun k => q k + q "offset"
  let a := fun x => x + q "screenY"*(q "nearX"-x)/q "nearY"
  let b := fun x => x + q "screenY"*(q "farX"-x)/q "farY"
  let x := atMat (pairs c)[0]!
  let y := atMat (pairs c)[1]!
  let visible := fun p => q "lo"< p ∧ p<q "hi"
  decide (visible (a x) ∧ visible (b x) ∧ visible (a y) ∧ visible (b y) ∧
         (a x-b x)*(a y-b y)<0)

def verdicts (s : List Int) : List Int :=
  ["C", "B", "A", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
