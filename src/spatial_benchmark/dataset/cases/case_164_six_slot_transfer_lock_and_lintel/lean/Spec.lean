import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def fields : List String :=
  ["Aentry", "Apitch", "Acargo", "Bentry", "Bpitch", "Bcargo",
   "Centry", "Cpitch", "Ccargo", "Dentry", "Dpitch", "Dcargo",
   "face", "lock", "offset", "bay", "floor",
   "Aroof", "Astack", "Broof", "Bstack", "Croof", "Cstack", "Droof", "Dstack",
   "beam_sector", "beam_roof"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let load := fun suffix : String => value (c ++ suffix)
  let fittedMouth := (load "entry" + value "offset") % 6
  let fittedKey := (value "face" - load "cargo") % 6
  let travel := load "pitch"
  let finalBay := (fittedMouth + travel - value "bay") % 6
  let totalHeight := load "stack" + value "floor"
  let sectorsToBeam := (value "beam_sector" - fittedMouth) % 6
  decide (
    (fittedMouth - fittedKey) % 6 = value "lock" ∧
    (finalBay = 0 ∨ finalBay = 1) ∧
    totalHeight < load "roof" ∧
    (travel ≤ sectorsToBeam ∨ totalHeight < value "beam_roof")
  )

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map fun c => if allowed s c then 1 else 0

end Survey
