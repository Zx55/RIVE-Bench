import SpatialProofs

namespace ArtsCenter

inductive Bay
  | low | high
  deriving DecidableEq, Repr

inductive Pick
  | a | b | c | d
  deriving DecidableEq, Repr

structure World where
  approach : Int
  left : Int
  right : Int
  branch : Bool
  returnRun : Int
  floor : Bay → Int
  canopy : Bay → Int
  sill : Pick → Int

def routeCourse (approach left right returnRun : Int) (branch : Bool) : Int :=
  approach + (if branch then right else left) + returnRun

def arrival (w : World) : Int := 180 * routeCourse w.approach w.left w.right w.returnRun w.branch

def reaches (w : World) (b : Bay) : Prop := arrival w = w.floor b

instance (w : World) (b : Bay) : Decidable (reaches w b) :=
  inferInstanceAs (Decidable (arrival w = w.floor b))

def within (w : World) (b : Bay) (p : Pick) : Prop :=
  w.floor b < w.sill p ∧ w.sill p < w.canopy b

instance (w : World) (b : Bay) (p : Pick) : Decidable (within w b p) :=
  inferInstanceAs (Decidable (w.floor b < w.sill p ∧ w.sill p < w.canopy b))

def accepts (w : World) (p : Pick) : Prop := ∃ b : Bay, reaches w b ∧ within w b p

structure Band where
  lo : Int
  hi : Int

def In (b : Band) (z : Int) : Prop := b.lo ≤ z ∧ z ≤ b.hi

instance (b : Band) (z : Int) : Decidable (In b z) :=
  inferInstanceAs (Decidable (b.lo ≤ z ∧ z ≤ b.hi))

structure Seen where
  approach : Int
  left : Int
  right : Int
  branch : Bool
  returnRun : Int
  floor : Bay → Band
  canopy : Bay → Band
  sill : Pick → Band

def recovered (e : Seen) : Int := 180 * routeCourse e.approach e.left e.right e.returnRun e.branch

structure Admits (e : Seen) (w : World) : Prop where
  approach : w.approach = e.approach
  left : w.left = e.left
  right : w.right = e.right
  branch : w.branch = e.branch
  returnRun : w.returnRun = e.returnRun
  floors : ∀ b, In (e.floor b) (w.floor b)
  canopies : ∀ b, In (e.canopy b) (w.canopy b)
  sills : ∀ p, In (e.sill p) (w.sill p)
  reachesBay : ∃ b, reaches w b

end ArtsCenter
