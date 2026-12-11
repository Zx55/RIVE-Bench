import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String :=
  ["Anorth","Asouth","Bnorth","Bsouth","Cnorth","Csouth","Dnorth","Dsouth",
   "mount","head0","head1","head2","head3","trucknorth","trucksouth","rise",
   "Alower","Alanding","Blower","Blanding","Clower","Clanding","Dlower","Dlanding",
   "Aupper_run","Alower_run","Bupper_run","Blower_run",
   "Cupper_run","Clower_run","Dupper_run","Dlower_run",
   "lane_span","truck_span","lower_release"]

def allowed (s : List Int) (c : String) : Bool :=
  let read := fun k : String => s[fields.idxOf k]!
  let pair := fun k : String => read (c ++ k)
  let a := pair "north"
  let b := (read "mount" - pair "south") % 4
  let head := fun n : Int => read ("head" ++ toString n)
  let upperEnter := pair "upper_run"
  let lowerEnter := pair "lower_run" + read "lower_release"
  let span := read "lane_span" + read "truck_span"
  decide ((a ≠ b ∨ upperEnter + span < lowerEnter ∨ lowerEnter + span < upperEnter) ∧
    read "trucknorth" < head a ∧ read "trucksouth" < head b ∧
    pair "lower" + read "rise" < pair "landing")

def verdicts (s : List Int) : List Int :=
  ["A","B","C","D"].map fun c => if allowed s c then 1 else 0

end Survey
