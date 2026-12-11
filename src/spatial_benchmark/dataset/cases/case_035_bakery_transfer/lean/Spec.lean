import SpatialProofs

namespace BakeryTransfer

inductive Choice where
  | a | b | c | d
  deriving DecidableEq

structure Point where
  x : Int
  y : Int
  deriving DecidableEq

structure Mouth where
  left : Int
  right : Int
  near : Int
  far : Int
  deriving DecidableEq

structure World where
  markedIntake : Nat
  gates : List Point
  mouths : Choice → Mouth
  radius : Int

def releaseCenter (w : World) : Point :=
  w.gates[w.markedIntake]?.getD ⟨0, 0⟩

def clearedMouth (m : Mouth) (p : Point) (r : Int) : Prop :=
  m.left < p.x - r ∧ p.x + r < m.right ∧
  m.near < p.y - r ∧ p.y + r < m.far

def Passes (w : World) (pick : Choice) : Prop :=
  clearedMouth (w.mouths pick) (releaseCenter w) w.radius

instance (w : World) (pick : Choice) : Decidable (Passes w pick) := by
  unfold Passes clearedMouth
  infer_instance

structure Band where
  lo : Int
  hi : Int

def In (b : Band) (p : Int) : Prop := b.lo ≤ p ∧ p ≤ b.hi

instance (b : Band) (p : Int) : Decidable (In b p) := by
  unfold In
  infer_instance

structure Box where
  x : Band
  y : Band

structure MouthBands where
  left : Band
  right : Band
  near : Band
  far : Band

def ContainsPoint (b : Box) (p : Point) : Prop :=
  In b.x p.x ∧ In b.y p.y

def ContainsMouth (b : MouthBands) (m : Mouth) : Prop :=
  In b.left m.left ∧ In b.right m.right ∧ In b.near m.near ∧ In b.far m.far

instance (b : Box) (p : Point) : Decidable (ContainsPoint b p) := by
  unfold ContainsPoint
  infer_instance

instance (b : MouthBands) (m : Mouth) : Decidable (ContainsMouth b m) := by
  unfold ContainsMouth
  infer_instance

structure Evidence where
  markedRank : Nat
  gate : Box
  mouths : Choice → MouthBands
  radius : Int

structure Admissible (e : Evidence) (w : World) : Prop where
  rank : w.markedIntake = e.markedRank
  radius : w.radius = e.radius
  gate : ContainsPoint e.gate (releaseCenter w)
  mouths : ∀ pick, ContainsMouth (e.mouths pick) (w.mouths pick)

end BakeryTransfer

namespace BakeryTransfer

structure Block where
  x : Band
  y : Band
  z : Band

def separated (a b : Block) : Prop :=
  a.x.hi < b.x.lo ∨ b.x.hi < a.x.lo ∨
  a.y.hi < b.y.lo ∨ b.y.hi < a.y.lo ∨
  a.z.hi < b.z.lo ∨ b.z.hi < a.z.lo

instance (a b : Block) : Decidable (separated a b) := by
  unfold separated
  infer_instance

def clearFromSupports (supports : List Block) (sweep : Block) : Bool :=
  supports.all (fun b => decide (separated b sweep))

def fullSweep (p : Point) (radius gateHeight rimHeight : Int) : Block :=
  ⟨⟨p.x - radius, p.x + radius⟩, ⟨p.y - radius, p.y + radius⟩,
    ⟨rimHeight - radius, gateHeight + radius⟩⟩

end BakeryTransfer
