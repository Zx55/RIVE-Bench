import SpatialProofs

namespace ReadingRoom

inductive Pick
  | a | b | c | d
  deriving DecidableEq

structure Point where
  x : Int
  y : Int

structure Pose where
  center : Point
  turned : Bool

structure Panel where
  left : Int
  right : Int
  near : Int
  far : Int

structure World where
  east : Bool
  toy : Point
  westPose : Pose
  eastPose : Pose
  panel : Pick → Panel

def selected (w : World) : Pose := if w.east then w.eastPose else w.westPose

def target (w : World) : Point :=
  let p := selected w
  if p.turned then
    ⟨p.center.x - w.toy.x, p.center.y - w.toy.y⟩
  else
    ⟨p.center.x + w.toy.x, p.center.y + w.toy.y⟩

abbrev inside (p : Point) (panel : Panel) : Prop :=
  panel.left < p.x ∧ p.x < panel.right ∧ panel.near < p.y ∧ p.y < panel.far

structure Band where
  lo : Int
  hi : Int

abbrev In (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

structure Box where
  x : Band
  y : Band

abbrev contains (b : Box) (p : Point) : Prop := In b.x p.x ∧ In b.y p.y

structure Edges where
  left : Band
  right : Band
  near : Band
  far : Band

abbrev panelFits (b : Edges) (p : Panel) : Prop :=
  In b.left p.left ∧ In b.right p.right ∧ In b.near p.near ∧ In b.far p.far

structure Seen where
  east : Bool
  turned : Bool
  toy : Box
  center : Box
  panel : Pick → Edges

def admits (e : Seen) (w : World) : Prop :=
  w.east = e.east ∧ (selected w).turned = e.turned ∧
    contains e.toy w.toy ∧ contains e.center (selected w).center ∧
    ∀ k, panelFits (e.panel k) (w.panel k)

def sum (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩

def sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def targetBox (e : Seen) : Box :=
  if e.turned then ⟨sub e.center.x e.toy.x, sub e.center.y e.toy.y⟩
  else ⟨sum e.center.x e.toy.x, sum e.center.y e.toy.y⟩

abbrev definiteInside (b : Box) (p : Edges) : Prop :=
  p.left.hi < b.x.lo ∧ b.x.hi < p.right.lo ∧ p.near.hi < b.y.lo ∧ b.y.hi < p.far.lo

abbrev definiteOutside (b : Box) (p : Edges) : Prop :=
  b.x.hi ≤ p.left.lo ∨ p.right.hi ≤ b.x.lo ∨
    b.y.hi ≤ p.near.lo ∨ p.far.hi ≤ b.y.lo

end ReadingRoom
