import SpatialProofs
import Lean

namespace Nursery

structure Band where
  lo : Int
  hi : Int
  deriving Repr

def Band.contains (b : Band) (u x : Int) : Prop :=
  b.lo * u ≤ x ∧ x ≤ b.hi * u

instance (b : Band) (u x : Int) : Decidable (b.contains u x) := by
  unfold Band.contains
  infer_instance

def Band.add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩
def Band.sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def Band.mul (a b : Band) : Band :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

def Band.scale (i : Int) (b : Band) : Band := (Band.mk i i).mul b
def Band.least (a b : Band) : Band := ⟨min a.lo b.lo, min a.hi b.hi⟩
def Band.most (a b : Band) : Band := ⟨max a.lo b.lo, max a.hi b.hi⟩
def Band.pos (a : Band) : Band := a.most ⟨0,0⟩

structure Rect (α : Type) where
  lx : α
  ly : α
  hx : α
  hy : α
  deriving DecidableEq

structure Shape (α : Type) where
  sx : α
  sy : α
  upperH : α
  lowerH : α
  stop : α
  upper : Rect α
  lower : Rect α
  bed : Fin 4 → Rect α
  second : Bool

structure Site extends Shape Int where
  s : Int

def Rect.fits (p : Rect Int) (b : Rect Band) (s : Int) : Prop :=
  b.lx.contains s p.lx ∧ b.ly.contains s p.ly ∧
  b.hx.contains s p.hx ∧ b.hy.contains s p.hy

instance (r : Rect Int) (b : Rect Band) (s : Int) : Decidable (r.fits b s) := by
  unfold Rect.fits
  infer_instance

def Site.fits (a : Site) (b : Shape Band) : Prop :=
  0 < a.s ∧ b.sx.contains a.s a.sx ∧ b.sy.contains a.s a.sy ∧
  b.upperH.contains a.s a.upperH ∧ b.lowerH.contains a.s a.lowerH ∧
  b.stop.contains a.s a.stop ∧ a.upper.fits b.upper a.s ∧ a.lower.fits b.lower a.s ∧
  (∀ i, (a.bed i).fits (b.bed i) a.s) ∧ a.second = b.second

instance (a : Site) (b : Shape Band) : Decidable (a.fits b) := by
  unfold Site.fits
  infer_instance

structure Arith (α : Type) where
  zero : α
  add : α → α → α
  sub : α → α → α
  mul : α → α → α
  least : α → α → α
  most : α → α → α

def exactArith : Arith Int := ⟨0, (·+·), (·-·), (·*·), min, max⟩
def rangeArith : Arith Band := ⟨⟨0,0⟩, Band.add, Band.sub, Band.mul, Band.least, Band.most⟩

def Arith.pos (a : Arith α) (v : α) : α := a.most v a.zero

-- Intersect two rectangles and clamp empty dimensions to zero at their low edge.
def Arith.cut (a : Arith α) (p q : Rect α) : Rect α :=
  let x := a.most p.lx q.lx
  let y := a.most p.ly q.ly
  ⟨x,y,a.most x (a.least p.hx q.hx),a.most y (a.least p.hy q.hy)⟩

def Arith.area (a : Arith α) (p : Rect α) : α :=
  a.mul (a.pos (a.sub p.hx p.lx)) (a.pos (a.sub p.hy p.ly))

-- p is the clipped upper shadow. q is the clipped lower shadow. Add the parts
-- of q to its left/right, then the two vertical outside pieces in their x overlap.
def Arith.union (a : Arith α) (p q : Rect α) : α :=
  let l := a.pos (a.sub (a.least q.hx p.lx) q.lx)
  let r := a.pos (a.sub q.hx (a.most q.lx p.hx))
  let m := a.pos (a.sub (a.least q.hx p.hx) (a.most q.lx p.lx))
  let d := a.pos (a.sub (a.least q.hy p.ly) q.ly)
  let u := a.pos (a.sub q.hy (a.most q.ly p.hy))
  let h := a.pos (a.sub q.hy q.ly)
  a.add (a.add (a.area p) (a.mul (a.add l r) h)) (a.mul m (a.add d u))

def Arith.project (a : Arith α) (k dx dy : α) (r : Rect α) : Rect α :=
  ⟨a.add (a.mul k r.lx) dx,a.add (a.mul k r.ly) dy,
   a.add (a.mul k r.hx) dx,a.add (a.mul k r.hy) dy⟩

def Arith.signal (a : Arith α) (k : α) (q : Shape α) (i : Fin 4) : α :=
  let t := a.project k a.zero a.zero (q.bed i)
  let p := a.project k (a.mul q.upperH q.sx) (a.mul q.upperH q.sy) q.upper
  let slide := if q.second then a.mul k q.stop else a.zero
  let b := a.project k (a.add (a.mul q.lowerH q.sx) slide) (a.mul q.lowerH q.sy) q.lower
  let shade := a.union (a.cut t p) (a.cut t b)
  a.sub (a.add shade shade) (a.area t)

def Site.more (p : Site) (i : Fin 4) : Prop :=
  0 < exactArith.signal (1000*p.s) p.toShape i
instance (p : Site) (i : Fin 4) : Decidable (p.more i) := by
  unfold Site.more
  infer_instance

def Source.guard (q : Shape Band) (i : Fin 4) := rangeArith.signal ⟨1000,1000⟩ q i

def Site.retains (base alt : Site) (drop : Nat) : Prop :=
  (drop ≠ 1 → base.sx = alt.sx ∧ base.sy = alt.sy) ∧
  (drop ≠ 2 → base.upperH = alt.upperH ∧ base.upper = alt.upper) ∧
  (drop ≠ 3 → base.lowerH = alt.lowerH ∧ base.stop = alt.stop ∧ base.lower = alt.lower) ∧
  (drop ≠ 4 → base.second = alt.second) ∧
  (drop ≠ 5 → ∀ i, base.bed i = alt.bed i)

instance (a b : Site) (drop : Nat) : Decidable (a.retains b drop) := by
  unfold Site.retains
  infer_instance

abbrev Coordinates (α : Type) := Fin 17 → α

def Shape.coordinates (q : Shape α) (i : Fin 4) (k : Fin 17) : α :=
  match k with
  | 0 => q.sx
  | 1 => q.sy
  | 2 => q.upperH
  | 3 => q.lowerH
  | 4 => q.stop
  | 5 => q.upper.lx
  | 6 => q.upper.ly
  | 7 => q.upper.hx
  | 8 => q.upper.hy
  | 9 => q.lower.lx
  | 10 => q.lower.ly
  | 11 => q.lower.hx
  | 12 => q.lower.hy
  | 13 => (q.bed i).lx
  | 14 => (q.bed i).ly
  | 15 => (q.bed i).hx
  | _ => (q.bed i).hy


def restoredShape (q : Coordinates α) (second : Bool) : Shape α where
  sx := q 0
  sy := q 1
  upperH := q 2
  lowerH := q 3
  stop := q 4
  upper := ⟨q 5,q 6,q 7,q 8⟩
  lower := ⟨q 9,q 10,q 11,q 12⟩
  bed := fun _ => ⟨q 13,q 14,q 15,q 16⟩
  second := second

def Site.restored (p : Site) (i : Fin 4) : Site :=
  { toShape := restoredShape (p.toShape.coordinates i) p.second, s := p.s }

def FitsOption (p : Site) (i : Fin 4) (q : Coordinates Band) (second : Bool) : Prop :=
  0 < p.s ∧ p.second = second ∧ ∀ k, (q k).contains p.s (p.toShape.coordinates i k)

inductive Tree where
  | leaf
  | split (k : Fin 17) (mid : Int) (less more : Tree)

def alter (q : Coordinates Band) (k : Fin 17) (v : Band) : Coordinates Band :=
  fun j => if j = k then v else q j

def Tree.bound (tree : Tree) (q : Coordinates Band) (second : Bool) : Band :=
  match tree with
  | .leaf => Source.guard (restoredShape q second) 0
  | .split k mid less more =>
    let l := less.bound (alter q k ⟨(q k).lo,mid⟩) second
    let r := more.bound (alter q k ⟨mid,(q k).hi⟩) second
    ⟨min l.lo r.lo,max l.hi r.hi⟩

end Nursery
