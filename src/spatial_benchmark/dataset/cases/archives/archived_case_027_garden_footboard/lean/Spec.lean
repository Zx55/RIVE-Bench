import SpatialProofs
import Std

namespace Footboard

inductive Board where
  | main | herbs | arbor
  deriving BEq, DecidableEq

inductive Site where
  | shed | west | arbor | herbs | stub | east | greenhouse | compost
  deriving BEq, DecidableEq

structure Marks where
  split : Bool
  brass : Bool
  deriving DecidableEq

structure World where
  removing : Board
  marks : Board → Marks
  coversArborApproach : Bool
  joinsEastStub : Bool

def Pair (a b i j : Site) : Bool := (a == i && b == j) || (a == j && b == i)

def Edge (w : World) (a b : Site) : Bool :=
  Pair a b .shed .west ||
  (Pair a b .west .arbor && !(w.removing == .arbor) && w.coversArborApproach) ||
  (Pair a b .west .herbs && !(w.removing == .herbs)) ||
  Pair a b .west .stub ||
  (Pair a b .west .east && !(w.removing == .main)) ||
  (Pair a b .stub .east && w.joinsEastStub) ||
  Pair a b .east .greenhouse ||
  Pair a b .east .compost

inductive Path (walks : Site → Site → Bool) : Site → Site → Prop where
  | refl (a : Site) : Path walks a a
  | step {a b c : Site} : walks a b = true → Path walks b c → Path walks a c

def Destination (i : Fin 4) : Site :=
  match i with
  | 0 => .greenhouse
  | 1 => .arbor
  | 2 => .compost
  | 3 => .herbs

def Answer (w : World) (i : Fin 4) : Prop := Path (Edge w) .shed (Destination i)

structure Observation where
  reference : Marks
  visibleMarks : Board → Marks
  arborApproach : Bool
  stubApproach : Bool

def Admits (e : Observation) (w : World) : Prop :=
  w.marks = e.visibleMarks ∧ e.visibleMarks w.removing = e.reference ∧
  w.coversArborApproach = e.arborApproach ∧ w.joinsEastStub = e.stubApproach

end Footboard
