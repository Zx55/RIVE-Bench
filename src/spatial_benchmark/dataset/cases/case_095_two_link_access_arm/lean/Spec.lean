import SpatialProofs

namespace AccessArm

structure Candidate where
  reachSquared : Int
  belowBranch : Int
  aboveBranch : Int

structure World where
  a : Candidate
  b : Candidate
  c : Candidate
  d : Candidate

inductive Option where
  | a | b | c | d

def option (w : World) : Option → Candidate
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

-- Branch margins are minima of guide-side and whole-segment separating axes.
def Fits (x : Candidate) := 0 ≤ x.reachSquared ∧ (0 < x.belowBranch ∨ 0 < x.aboveBranch)

instance (x : Candidate) : Decidable (Fits x) := by
  unfold Fits
  infer_instance

def outcome (w : World) (q : Option) := Fits (option w q)

instance (w : World) (q : Option) : Decidable (outcome w q) := by
  unfold outcome
  infer_instance

structure Band where
  lo : Int
  hi : Int

def Contains (b : Band) (x : Int) := b.lo ≤ x ∧ x ≤ b.hi

instance (b : Band) (x : Int) : Decidable (Contains b x) := by
  unfold Contains
  infer_instance

structure OptionBands where
  reach : Band
  below : Band
  above : Band

def Observe (b : OptionBands) (x : Candidate) :=
  Contains b.reach x.reachSquared ∧ Contains b.below x.belowBranch ∧
  Contains b.above x.aboveBranch

instance (b : OptionBands) (x : Candidate) : Decidable (Observe b x) := by
  unfold Observe
  infer_instance

structure Evidence where
  a : OptionBands
  b : OptionBands
  c : OptionBands
  d : OptionBands

def Admits (e : Evidence) (w : World) :=
  Observe e.a w.a ∧ Observe e.b w.b ∧ Observe e.c w.c ∧ Observe e.d w.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end AccessArm
