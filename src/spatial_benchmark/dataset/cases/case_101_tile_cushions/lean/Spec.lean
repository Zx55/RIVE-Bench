import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accept (read : List Int) (option : Nat) : Bool :=
   let x := read[0]!
   let h := read[1]!
   let origin := read[6 + option]!
   let rise := read[10 + option]!
   let run := read[14 + option]!
   let atFar := origin * run + rise * x
   let virtual := origin * run + rise * 2 * x
   let return2 := 2 * (2 * h * run - virtual)
   let inBay (i : Nat) := read[i]! * run < return2 ∧ return2 < read[i+1]! * run
   decide (0 < rise ∧ 0 < run ∧ atFar < h*run ∧ h*run < virtual ∧ virtual < 2*h*run
      ∧ (inBay 2 ∨ inBay 4))

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i => if accept read i then 1 else 0

end Survey
