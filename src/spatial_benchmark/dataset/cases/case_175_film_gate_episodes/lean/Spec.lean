import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["stop", "s1lA", "s1rA", "s2lA", "s2rA", "g1lA", "g1rA", "g2lA", "g2rA", "s1lB", "s1rB", "s2lB", "s2rB", "g1lB", "g1rB", "g2lB", "g2rB", "s1lC", "s1rC", "s2lC", "s2rC", "g1lC", "g1rC", "g2lC", "g2rC", "s1lD", "s1rD", "s2lD", "s2rD", "g1lD", "g1rD", "g2lD", "g2rD"]

def live (s : List Int) (c : String) (a b : String) : Bool :=
  let v := fun k => s[fields.idxOf k]!
  let lo := max 0 (max (v ("s"++a++"l"++c)) (v ("g"++b++"l"++c)))
  let hi := min (v "stop") (min (v ("s"++a++"r"++c)) (v ("g"++b++"r"++c)))
  lo < hi

def accepts (s : List Int) (c : String) : Bool :=
  let windows := [live s c "1" "1",live s c "1" "2",live s c "2" "1",live s c "2" "2"]
  (windows.filter id).length = 2

def verdicts (s : List Int) : List Int :=
  ["D", "B", "C", "A"].map (fun c => if accepts s c then 1 else 0)

end Survey
