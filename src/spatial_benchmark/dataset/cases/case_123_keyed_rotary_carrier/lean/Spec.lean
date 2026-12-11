import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String :=
  ["openBelt", "east", "west", "xA", "yA", "xB", "yB", "xC", "yC", "xD", "yD",
   "nA", "sA", "nB", "sB", "nC", "sC", "nD", "sD"]

/-- A quarter-turn radial finger sweeps its signed quadrant up to the tip radius. -/
def sweepHits (along across squaredRadius reach : Int) : Prop :=
  0 ≤ along ∧ 0 ≤ across ∧ squaredRadius ≤ reach * reach

instance (along across squaredRadius reach : Int) :
    Decidable (sweepHits along across squaredRadius reach) := by
  unfold sweepHits
  infer_instance

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let east := value "east"
  let west := -(value "west")
  let x := value ("x" ++ c)
  let y := value ("y" ++ c)
  let north := value ("n" ++ c)
  let south := -(value ("s" ++ c))
  let ccw := value "openBelt" = 1
  let turningY := if ccw then y else -y
  let rsq := x*x + y*y
  let atNorth := if ccw then east else west
  let atSouth := if ccw then west else east
  decide (¬ sweepHits x turningY rsq east ∧
          ¬ sweepHits (-x) (-turningY) rsq west ∧
          atNorth < north ∧ atSouth < south)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
