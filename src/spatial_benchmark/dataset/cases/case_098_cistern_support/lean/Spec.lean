import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def bit (mask index : Nat) : Int := ((mask / 2^index) % 2 : Nat)

def pop (mask : Nat) : Int := ((List.range 4).map (bit mask)).foldl (·+·) 0

def rows (read : List Int) (n : Nat) : List Nat :=
  (List.range 16).filter fun v => pop v == read[n]!

def valueAt (grid : List Nat) (row col : Nat) : Int := bit grid[row]! col

def valid (read : List Int) (grid : List Nat) : Bool :=
  valueAt grid 1 3 == read[8]! && valueAt grid 2 0 == read[9]! &&
  (List.range 4).all fun col =>
    (((List.range 4).map fun row => valueAt grid row col).foldl (·+·) 0) == read[col+4]!

def candidates (read : List Int) : List (List Nat) :=
   (((rows read 0).flatMap fun a =>
      (rows read 1).flatMap fun b =>
        (rows read 2).flatMap fun c =>
          (rows read 3).map fun d => [a,b,c,d])).filter (valid read)

def supports (read : List Int) (grid : List Nat) (option : Nat) : Bool :=
  let i := 10 + 4*option
  valueAt grid read[i+1]!.toNat read[i]!.toNat == 1 &&
    valueAt grid read[i+3]!.toNat read[i+2]!.toNat == 1

def verdicts (read : List Int) : List Int :=
  let states := candidates read
  (List.range 4).map fun option =>
    if !states.isEmpty && states.all (fun grid => supports read grid option) then 1 else 0

end Survey
