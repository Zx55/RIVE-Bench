import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def clears (read : List Int) (choice : Nat) : Bool :=
  let dr := read[0]!
  let db := read[1]!
  let vr := read[3]!
  let vb := read[4]!
  let pr := read[2]! + read[5]!
  let pb := read[2]! + read[6]!
  let tr := read[7 + 2*choice]!
  let tb := read[8 + 2*choice]!
  let er := (tr*vr + dr + pr) * vb
  let sr := (tr*vr + dr - pr) * vb
  let eb := (tb*vb + db + pb) * vr
  let sb := (tb*vb + db - pb) * vr
  decide (er < sb ∨ eb < sr)

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i => if clears read i then 1 else 0

end Survey
