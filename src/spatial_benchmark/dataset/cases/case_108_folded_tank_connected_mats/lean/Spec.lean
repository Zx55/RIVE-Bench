import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def tr (keepFold : Bool) (s : List Int) (i : Nat) : Int :=
  let left := i < 17
  let valley := if left then s[3]! else s[4]!
  let x0 := s[i]!
  let x1 := s[i+1]!
  let y0 := s[i+2]!
  let y1 := s[i+3]!
  let level := if s[8]! > 0 then s[5]! else s[6]!
  let lowToFold := min (Int.ofNat (x0-valley).natAbs) (Int.ofNat (x1-valley).natAbs)
  let minD := if keepFold && decide (x0 ≤ valley ∧ valley ≤ x1) then 0 else lowToFold
  let maxD := max (Int.ofNat (x0-valley).natAbs) (Int.ofNat (x1-valley).natAbs)
  let minZ := 12*s[0]! + 2*s[1]!*minD + s[2]!*y0
  let maxZ := 12*s[0]! + 2*s[1]!*maxD + s[2]!*y1
  if (left ∨ s[7]! < level) ∧ minZ < 12*level ∧ 12*level < maxZ then 1 else 0

def verdicts (s : List Int) : List Int := [9,13,17,21].map (tr true s)

def cornerVerdicts (s : List Int) : List Int := [9,13,17,21].map (tr false s)

end Survey
