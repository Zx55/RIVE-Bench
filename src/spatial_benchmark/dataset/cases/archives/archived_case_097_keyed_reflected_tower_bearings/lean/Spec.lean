import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (x y : Int) : Bool :=
  let mount := s[8]!
  let reverse := s[9]!
  let firstx := s[10]!
  let firsty := s[11]!
  let lastx := s[12]!
  let lasty := s[13]!
  let ax := if mount = 0 then x else -y
  let ay := if mount = 0 then y else x
  let bx := if reverse = 0 then ax else -ax
  decide (0 < bx * firstx + ay * firsty ∧ 0 < bx * lastx + ay * lasty)

def verdicts (s : List Int) : List Int :=
  [candidate s s[0]! s[1]!, candidate s s[2]! s[3]!, candidate s s[4]! s[5]!, candidate s s[6]! s[7]!].map (fun allowed => if allowed then 1 else 0)

end Survey
