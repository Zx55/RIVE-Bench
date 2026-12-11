import SpatialProofs

namespace GuideTray

structure Rect where
  left : Int
  right : Int
  bottom : Int
  top : Int

structure World where
  window : Rect
  a : Rect
  b : Rect
  c : Rect
  d : Rect

inductive Option where
  | a | b | c | d

def patch (w : World) : Option → Rect
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

-- Point witnesses use degenerate rectangles in the same transverse frame.
def KnotCovered (inner outer : Rect) : Prop :=
  outer.left ≤ inner.left ∧ inner.right ≤ outer.right ∧
  outer.bottom ≤ inner.bottom ∧ inner.top ≤ outer.top

instance (inner outer : Rect) : Decidable (KnotCovered inner outer) := by
  unfold KnotCovered
  infer_instance

def outcome (w : World) (o : Option) := KnotCovered (patch w o) w.window

instance (w : World) (o : Option) : Decidable (outcome w o) := by
  unfold outcome
  infer_instance

structure Band where
  lo : Int
  hi : Int

def Contains (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

instance (b : Band) (x : Int) : Decidable (Contains b x) := by
  unfold Contains
  infer_instance

structure RectObs where
  left : Band
  right : Band
  bottom : Band
  top : Band

def Observe (box : RectObs) (rect : Rect) : Prop :=
  Contains box.left rect.left ∧ Contains box.right rect.right ∧
  Contains box.bottom rect.bottom ∧ Contains box.top rect.top

instance (b : RectObs) (r : Rect) : Decidable (Observe b r) := by
  unfold Observe
  infer_instance

structure Evidence where
  window : RectObs
  a : RectObs
  b : RectObs
  c : RectObs
  d : RectObs

def Admits (e : Evidence) (w : World) : Prop :=
  Observe e.window w.window ∧ Observe e.a w.a ∧ Observe e.b w.b ∧
  Observe e.c w.c ∧ Observe e.d w.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end GuideTray
