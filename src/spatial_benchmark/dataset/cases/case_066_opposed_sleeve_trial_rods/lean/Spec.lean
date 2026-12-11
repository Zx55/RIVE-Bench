import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String :=
  ["Ax","Ay0","Ay1","Az0","Az1","Bx","By0","By1","Bz0","Bz1",
   "Cx","Cy0","Cy1","Cz0","Cz1","Dx","Dy0","Dy1","Dz0","Dz1",
   "near_in","near_out","near_radius","far_in","far_out","far_radius","far_y","far_z"]

def val (s : List Int) (k : String) : Int := s[fields.idxOf k]!

def tiltSafe (s : List Int) (c : String) : Bool :=
  let f := fun k => val s (c ++ k)
  let t := f "x"
  let dy := f "y1" - f "y0"
  let dz := f "z1" - f "z0"
  decide (36 * (t*t + dy*dy + dz*dz) < 49 * t*t)

def fits (s : List Int) (c : String) (a b cy cz r extra : Int) : Bool :=
  let f := fun k => val s (c ++ k)
  let t := f "x"
  let radiusTimesT := (20*r - extra) * t
  let inside := fun x =>
    let y := (f "y0" - cy) * t + (f "y1" - f "y0") * x
    let z := (f "z0" - cz) * t + (f "z1" - f "z0") * x
    decide (400 * (y*y + z*z) < radiusTimesT * radiusTimesT)
  decide (0 ≤ a ∧ a < b ∧ b ≤ t) && inside a && inside b

def allowed (s : List Int) (c : String) (extra : Int) : Bool :=
  fits s c (val s "near_in") (val s "near_out") 0 0 (val s "near_radius") extra &&
  fits s c (val s "far_in") (val s "far_out") (val s "far_y") (val s "far_z") (val s "far_radius") extra

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map fun c => if allowed s c 7 then 1 else 0

def physicalBracket (s : List Int) : Bool :=
  ["A", "B", "C", "D"].all fun c => tiltSafe s c && (allowed s c 7 == allowed s c 0)

end Survey
