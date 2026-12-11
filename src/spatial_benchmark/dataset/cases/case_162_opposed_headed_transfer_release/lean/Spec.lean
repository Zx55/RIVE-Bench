import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

/-- The drive advances one timing unit per tick until the first marked stop. -/
def travelAt (time gate trip : Int) : Int :=
  min (max 0 (time - gate)) trip

def sampledGaps (s : List Int) (option : Nat) (north south : Int) : List Int :=
  let northStart := s[20]!
  let southStart := s[21]!
  let pitch := s[22]!
  let northTrip := (north - northStart) % 4 * pitch
  let southTrip := (south - southStart) % 4 * pitch
  let northGate := s[24 + 2*option]!
  let southGate := s[25 + 2*option]!
  let initial := (southStart - northStart) % 4 * pitch
  let critical := [0, northGate, southGate, northGate+northTrip, southGate+southTrip]
  critical.map (fun time =>
    initial + travelAt time southGate southTrip - travelAt time northGate northTrip)

def clearSweep (s : List Int) (option : Nat) (north south : Int) : Bool :=
  (sampledGaps s option north south).all
    (fun gap => decide (s[23]! < gap ∧ gap < 4*s[22]! - s[23]!))

def candidate (s : List Int) (i : Nat) : Bool :=
  let north := (s[2*i]! + s[16]!) % 4
  let south := (s[17]! - s[9+2*i]!) % 4
  let northFin := (north + s[1+2*i]!) % 4
  let southFin := (south + s[8+2*i]!) % 4
  decide (northFin = s[18]! ∧ southFin = s[19]!) && clearSweep s i north south

def verdicts (s : List Int) : List Int :=
  (List.range 4).map (fun i => if candidate s i then 1 else 0)

end Survey
