import SpatialProofs

namespace IndexedShuttle

structure Pt where
  x : Int
  y : Int

structure World where
  h0 : Pt
  h1 : Pt
  h2 : Pt
  h3 : Pt
  slide : Pt
  pivot : Pt
  loadCCW : Bool
  outputCCW : Bool
  a : Pt
  b : Pt
  c : Pt
  d : Pt

inductive Option where
  | a | b | c | d

structure Range where
  lo : Int
  hi : Int

structure Box where
  x : Range
  y : Range

structure Evidence where
  h0 : Box
  h1 : Box
  h2 : Box
  h3 : Box
  dockOrigin : Box
  loadCCW : Bool
  outputCCW : Bool
  a : Box
  b : Box
  c : Box
  d : Box

def Inside (win : Range) (value : Int) := win.lo ≤ value ∧ value ≤ win.hi
def Observe (win : Box) (p : Pt) := Inside win.x p.x ∧ Inside win.y p.y

instance (win : Range) (value : Int) : Decidable (Inside win value) := by
  unfold Inside
  infer_instance

instance (win : Box) (p : Pt) : Decidable (Observe win p) := by
  unfold Observe
  infer_instance

def add (p q : Pt) : Pt := ⟨p.x + q.x, p.y + q.y⟩
def diff (p q : Pt) : Pt := ⟨p.x - q.x, p.y - q.y⟩
def rot (ccw : Bool) (p : Pt) : Pt :=
  if ccw then ⟨-p.y, p.x⟩ else ⟨p.y, -p.x⟩

def dockOrigin (w : World) : Pt := add w.pivot (rot w.outputCCW (diff w.slide w.pivot))

def arrival (w : World) (p : Pt) : Pt :=
  add (dockOrigin w) (rot w.outputCCW (rot w.loadCCW p))

def Admits (e : Evidence) (w : World) :=
  Observe e.h0 w.h0 ∧ Observe e.h1 w.h1 ∧ Observe e.h2 w.h2 ∧ Observe e.h3 w.h3 ∧
  Observe e.dockOrigin (dockOrigin w) ∧ e.loadCCW = w.loadCCW ∧ e.outputCCW = w.outputCCW ∧
  Observe e.a w.a ∧ Observe e.b w.b ∧ Observe e.c w.c ∧ Observe e.d w.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def tip (w : World) : Option → Pt
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

-- A circular tip of radius 9 mm fits through a square hole of half-width
-- 44 mm exactly when its whole projection stays within the square.
def Enters (p q : Pt) : Prop :=
  -35 ≤ q.x - p.x ∧ q.x - p.x ≤ 35 ∧ -35 ≤ q.y - p.y ∧ q.y - p.y ≤ 35

instance (p q : Pt) : Decidable (Enters p q) := by unfold Enters; infer_instance

def outcome (w : World) (opt : Option) : Prop :=
  Enters (arrival w w.h0) (tip w opt) ∨ Enters (arrival w w.h1) (tip w opt) ∨
  Enters (arrival w w.h2) (tip w opt) ∨ Enters (arrival w w.h3) (tip w opt)

instance (w : World) (opt : Option) : Decidable (outcome w opt) := by unfold outcome; infer_instance

end IndexedShuttle
