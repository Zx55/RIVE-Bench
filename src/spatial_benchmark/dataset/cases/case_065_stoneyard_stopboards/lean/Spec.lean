import SpatialProofs

namespace StoneYard

abbrev Bay := Fin 5
abbrev Board := Fin 4
abbrev Throat := Fin 6

structure Measures (α : Type) where
  head : α
  crest : Throat → α
  rim : α

structure World where
  unit : Int
  feed : Bay
  mate : Bay
  height : Measures Int

structure Readings where
  feed : Bay
  mate : Bay
  height : Measures (Int × Int)

def bounds (band : Int × Int) (unit x : Int) : Prop :=
  band.1 * unit ≤ x ∧ x ≤ band.2 * unit

def Admits (r : Readings) (w : World) : Prop :=
  0 < w.unit ∧ w.feed = r.feed ∧ w.mate = r.mate ∧
  bounds r.height.head w.unit w.height.head ∧
  (∀ t, bounds (r.height.crest t) w.unit (w.height.crest t)) ∧
  bounds r.height.rim w.unit w.height.rim

def stable (r : Readings) : Prop :=
  r.height.head.2 < r.height.rim.1 ∧
  ∀ t, (r.height.crest t).2 < r.height.head.1 ∨
       r.height.head.2 ≤ (r.height.crest t).1

instance (r : Readings) : Decidable (stable r) := by
  unfold stable
  infer_instance

structure Network where
  feed : Bay
  mate : Bay
  enabled : Throat → Bool

def starts (t : Throat) : Bay := (#v[0, 0, 1, 2, 0, 2] : Vector Bay 6).get t

def ends (n : Network) (t : Throat) : Bay :=
  (#v[4, 1, 2, 3, 1, n.mate] : Vector Bay 6).get t

def actual (w : World) : Network :=
  ⟨w.feed, w.mate, fun t => decide (w.height.crest t < w.height.head)⟩

def inferred (r : Readings) : Network :=
  ⟨r.feed, r.mate, fun t => decide ((r.height.crest t).2 < r.height.head.1)⟩

def adjacent (n : Network) (b : Board) (x y : Bay) : Bool :=
  (List.finRange 6).any fun t =>
    n.enabled t && t.val != b.val &&
    ((x == starts t && y == ends n t) || (x == ends n t && y == starts t))

inductive Reach (n : Network) (b : Board) : Bay → Prop
  | fed : Reach n b n.feed
  | pass {u : Bay} (v : Bay) : Reach n b u → adjacent n b u v = true → Reach n b v

def target (n : Network) (b : Board) : Prop :=
  Reach n b 4 ∧ ¬ Reach n b 3

def answer (w : World) (b : Board) : Prop := target (actual w) b

def closedCheck (n : Network) (b : Board) (zone : Bay → Bool) : Bool :=
  (List.finRange 5).all fun u => (List.finRange 5).all fun v =>
    !(zone u && adjacent n b u v) || zone v

def SameRemaining (i : Fin 5) (a b : Readings) : Prop :=
  (i ≠ 0 → a.feed = b.feed) ∧
  (i ≠ 1 → a.height.crest 0 = b.height.crest 0 ∧ a.height.crest 1 = b.height.crest 1 ∧
            a.height.crest 4 = b.height.crest 4) ∧
  (i ≠ 2 → a.height.crest 2 = b.height.crest 2 ∧ a.height.crest 3 = b.height.crest 3 ∧
            a.height.crest 5 = b.height.crest 5) ∧
  (i ≠ 3 → a.height.head = b.height.head) ∧
  (i ≠ 4 → a.mate = b.mate)

end StoneYard
