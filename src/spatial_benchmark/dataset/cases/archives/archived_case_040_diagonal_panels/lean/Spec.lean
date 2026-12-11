import SpatialProofs

namespace DiagonalPanels

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure Span where
  x : Int
  y : Int
  deriving DecidableEq

structure World where
  northeast : Bool
  panels : Mark → Span
  diameter : Mark → Int
  scaleNum : Int
  scaleDen : Int

def absI (k : Int) : Int := if k < 0 then -k else k

def transverse (dir : Bool) (side : Span) : Int :=
  absI (if dir then side.x-side.y else side.x+side.y)

-- Multiplying the whole optical width by sqrt(2) leaves an integer
-- transverse part plus sqrt(2) times the panel's rounded end diameter.
def scaledWidth (w : World) (choice : Mark) : Int :=
  transverse w.northeast (w.panels choice)*w.scaleDen + w.diameter choice*w.scaleNum

def widerOrSame (w : World) (candidate rival : Mark) : Prop :=
  candidate = rival ∨ scaledWidth w rival < scaledWidth w candidate

def widest (w : World) (candidate : Mark) : Prop :=
  widerOrSame w candidate .a ∧ widerOrSame w candidate .b ∧
  widerOrSame w candidate .c ∧ widerOrSame w candidate .d

instance (w : World) (mark : Mark) : Decidable (widest w mark) := by
  unfold widest widerOrSame
  infer_instance

structure Evidence where
  northeast : Bool
  panels : Mark → Span

def near (actual marked : Int) : Prop := marked-20 ≤ actual ∧ actual ≤ marked+20

def agreeSpan (actual marked : Span) : Prop := near actual.x marked.x ∧ near actual.y marked.y

def diameterOK (actual : Int) : Prop := 140 ≤ actual ∧ actual ≤ 156

def scaleOK (w : World) : Prop :=
  0 < w.scaleDen ∧ w.scaleDen ≤ w.scaleNum ∧ w.scaleNum ≤ 2*w.scaleDen

def Admits (e : Evidence) (w : World) : Prop :=
  w.northeast = e.northeast ∧ scaleOK w ∧
  ∀ m, agreeSpan (w.panels m) (e.panels m) ∧ diameterOK (w.diameter m)

def largerMarked (e : Evidence) (candidate rival : Mark) : Prop :=
  transverse e.northeast (e.panels rival) + 113 ≤ transverse e.northeast (e.panels candidate)

def goodPair (e : Evidence) (candidate rival : Mark) : Prop :=
  candidate = rival ∨ largerMarked e candidate rival

def markedWidest (e : Evidence) (candidate : Mark) : Prop :=
  goodPair e candidate .a ∧ goodPair e candidate .b ∧
  goodPair e candidate .c ∧ goodPair e candidate .d

instance (e : Evidence) (candidate : Mark) : Decidable (markedWidest e candidate) := by
  unfold markedWidest goodPair largerMarked
  infer_instance

instance (e : Evidence) (candidate rival : Mark) : Decidable (largerMarked e candidate rival) := by
  unfold largerMarked
  infer_instance

end DiagonalPanels
