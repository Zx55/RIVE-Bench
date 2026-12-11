import SpatialProofs

namespace Survey

abbrev Pair := Int × Int
abbrev Position := Int × Int × Int

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def pair (s : List Int) (i : Nat) : Pair := (s[i]!, s[i+1]!)

def spots (s : List Int) (i : Nat) : List Pair :=
  [pair s i, pair s (i+2), pair s (i+4)]

def sameFilm (observed proposed : List Pair) : Bool :=
  proposed.length == observed.length &&
    observed.all (fun p => proposed.count p == observed.count p)

def clouds (s : List Int) : List (List Position) := Id.run do
  let xy := spots s 0
  let xz := spots s 6
  let yz := spots s 12
  let levels := (xz.map Prod.snd).eraseDups
  let mut models := []
  for a in levels do
    for b in levels do
      for c in levels do
        let candidate := (xy.zip [a,b,c]).map fun ((x,y),z) => (x,y,z)
        let fxz := candidate.map fun (x,_,z) => (x,z)
        let fyz := candidate.map fun (_,y,z) => (y,z)
        if sameFilm xz fxz && sameFilm yz fyz then
          models := candidate :: models
  return models

def centerlineSquaredDistances (s : List Int) (i : Nat) : List Int :=
  let lo := min s[18]! s[19]!
  let hi := max s[18]! s[19]!
  let (y,z) := pair s i
  match clouds s with
  | [model] => model.map fun (x,b,c) =>
      let dx := max 0 (max (lo-x) (x-hi))
      dx*dx + (y-b)*(y-b) + (z-c)*(z-c)
  | _ => []

def physicalOrder : List Nat := [20, 26, 22, 24]

def separated (s : List Int) (i : Nat) : Bool :=
  let distances := centerlineSquaredDistances s i
  !distances.isEmpty && distances.all (fun gap => decide (9 < 4 * gap))

def admitsRadiusCheck (s : List Int) (i : Nat) : Bool :=
  separated s i || (centerlineSquaredDistances s i).contains 0

def verdicts (s : List Int) : List Int :=
  physicalOrder.map fun i => if separated s i then 1 else 0

end Survey
