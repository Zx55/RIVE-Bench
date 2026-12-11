import SpatialProofs

namespace ResetSlide

structure Tab where
  upper : Bool
  offset : Int

structure Cover where
  left : Tab
  right : Tab

structure World where
  high : Bool
  reversed : Bool
  upperTravel : Int
  lowerTravel : Int
  a : Cover
  b : Cover
  c : Cover
  d : Cover

inductive Option where
  | a | b | c | d

def cover (w : World) : Option → Cover
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

def offset (w : World) (tab : Tab) : Int :=
  tab.offset + if tab.upper == (w.high != w.reversed) then
    if tab.upper then w.upperTravel else w.lowerTravel
  else 0

def Clear (x : Int) : Prop := x < -31 ∨ 31 < x

instance (x : Int) : Decidable (Clear x) := by
  unfold Clear
  infer_instance

def outcome (w : World) (o : Option) :=
  Clear (offset w (cover w o).left) ∧ Clear (offset w (cover w o).right)

instance (w : World) (o : Option) : Decidable (outcome w o) := by
  unfold outcome
  infer_instance

structure Band where
  lo : Int
  hi : Int

def Contains (b : Band) (x : Int) := b.lo ≤ x ∧ x ≤ b.hi

instance (b : Band) (x : Int) : Decidable (Contains b x) := by
  unfold Contains
  infer_instance

structure CoverBand where
  left : Band
  right : Band

structure Evidence where
  a : CoverBand
  b : CoverBand
  c : CoverBand
  d : CoverBand

def Observe (b : CoverBand) (w : World) (o : Option) :=
  Contains b.left (offset w (cover w o).left) ∧
  Contains b.right (offset w (cover w o).right)

instance (b : CoverBand) (w : World) (o : Option) : Decidable (Observe b w o) := by
  unfold Observe
  infer_instance

def Admits (e : Evidence) (w : World) :=
  Observe e.a w .a ∧ Observe e.b w .b ∧ Observe e.c w .c ∧ Observe e.d w .d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end ResetSlide
