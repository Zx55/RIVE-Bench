import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def fields : List String :=
  ["tray", "load", "ballast", "baly", "rail", "seat", "Ax", "Ay", "Bx", "By",
   "Cx", "Cy", "Dx", "Dy", "xmin", "xmax", "ymin", "ymax", "hinge",
   "left_x", "right_x", "ballast_fit", "hinge_x"]

def candidate (s : List Int) (letter : String) : Bool :=
  let v := fun key : String => s[fields.idxOf key]!
  let x := v (letter ++ "x")
  let y := v (letter ++ "y")
  let ballastX := if v "ballast_fit" = 0 then v "left_x" else v "right_x"
  let px := if v "seat" = 0 then v "rail" + x else v "rail" - x
  let mx := px * v "load" + v "ballast" * ballastX
  let my := y * v "load" + v "ballast" * v "baly"
  let mass := v "tray" + v "load" + v "ballast"
  let dx := px - v "hinge_x"
  let displacement := if dx < 0 then -dx else dx
  decide (v "xmin" * mass < mx ∧ mx < v "xmax" * mass ∧ v "ymin" * mass < my ∧
    my < v "ymax" * mass ∧ displacement * v "load" < v "hinge")

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun letter => if candidate s letter then 1 else 0)

end Survey
