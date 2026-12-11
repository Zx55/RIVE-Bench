import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def rmax (a b : Rat) : Rat := if a < b then b else a
def rmin (a b : Rat) : Rat := if a < b then a else b

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev Affine := Rat × Rat
abbrev Band := Rat × Rat

def constrain (w : Band) (lo hi : Affine) : Band :=
  if lo.1 < hi.1 then
    let b := (hi.2-lo.2)/(lo.1-hi.1)
    (rmax w.1 b,w.2)
  else if hi.1 < lo.1 then
    let b := (hi.2-lo.2)/(lo.1-hi.1)
    (w.1,rmin w.2 b)
  else if lo.2 < hi.2 then w else (0,-1)

def projected (s : List Int) (n f : Nat) : Band :=
  let width := s[3]! - s[0]!
  let mk (x y : Int) : Affine :=
    (mkRat (s[0]!-x) (s[3]!-x).natAbs, mkRat (width*y) (s[3]!-x).natAbs)
  let ls : List Affine := [(0,mkRat s[4]! 1), mk s[1]! s[n]!, mk s[2]! s[f]!]
  let hs : List Affine := [(0,mkRat s[5]! 1), mk s[1]! s[n+1]!, mk s[2]! s[f+1]!]
  ls.foldl (fun w l => hs.foldl (fun ww h => constrain ww l h) w) (-1000,1000)

def verdicts (s : List Int) : List Int :=
  let bands := [(6,10),(6,12),(8,10),(8,12)].map fun (i,j) => projected s i j
  [14,16,18,20].map fun i =>
    if bands.any (fun (a,b) => decide (a < mkRat s[i]! 1 ∧ mkRat s[i+1]! 1 < b)) then 1 else 0

end Survey
