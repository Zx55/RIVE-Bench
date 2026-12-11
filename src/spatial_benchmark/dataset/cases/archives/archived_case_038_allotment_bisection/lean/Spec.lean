import SpatialProofs

namespace AllotmentBisection

open SpatialProofs

abbrev Choice := Fin 4

structure Point (α : Type) where
  x : α
  y : α

structure Rect (α : Type) where
  xmin : α
  xmax : α
  ymin : α
  ymax : α

structure Bed (α : Type) where
  outside : Rect α
  notch : Rect α
  hasNotch : Bool

structure Scene (α : Type) where
  near : Point α
  far : Point α
  bed : Choice → Bed α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def D (w : World) : Int := w.far.y - w.near.y

def line (w : World) (y : Int) : Int :=
  (w.far.y - y) * w.near.x + (y - w.near.y) * w.far.x

def height (r : Rect Int) : Int := r.ymax - r.ymin
def area (r : Rect Int) : Int := height r * (r.xmax - r.xmin)
def absI (a : Int) : Int := max a (-a)

def leftOf (w : World) (r : Rect Int) : Prop :=
  line w r.ymin ≤ D w * r.xmin ∧ line w r.ymax ≤ D w * r.xmin

instance (w : World) (r : Rect Int) : Decidable (leftOf w r) := by
  unfold leftOf
  infer_instance

def signed (w : World) (r : Rect Int) : Int :=
  if leftOf w r then -(D w * area r)
  else height r * (line w r.ymin + line w r.ymax - D w * (r.xmin + r.xmax))

def score (w : World) (k : Choice) : Int :=
  let b := w.bed k
  absI (signed w b.outside - if b.hasNotch then signed w b.notch else 0)

def fullArea (w : World) (k : Choice) : Int :=
  let b := w.bed k
  area b.outside - if b.hasNotch then area b.notch else 0

def moreEven (w : World) (a b : Choice) : Prop :=
  score w a * fullArea w b < score w b * fullArea w a

instance (w : World) (a b : Choice) : Decidable (moreEven w a b) := by
  unfold moreEven
  infer_instance

def PointSeen (e : Point Interval) (w : Point Int) : Prop :=
  e.x.Contains w.x ∧ e.y.Contains w.y

def RectSeen (e : Rect Interval) (w : Rect Int) : Prop :=
  e.xmin.Contains w.xmin ∧ e.xmax.Contains w.xmax ∧
  e.ymin.Contains w.ymin ∧ e.ymax.Contains w.ymax

def BedsSeen (e : Observation) (w : World) : Prop :=
  ∀ k, RectSeen (e.bed k).outside (w.bed k).outside ∧
       RectSeen (e.bed k).notch (w.bed k).notch ∧ (e.bed k).hasNotch = (w.bed k).hasNotch

def Admits (e : Observation) (w : World) : Prop :=
  PointSeen e.near w.near ∧ PointSeen e.far w.far ∧ BedsSeen e w

def const (v : Int) : Interval := ⟨v, v⟩
def plus (x y : Interval) : Interval := ⟨x.lo + y.lo, x.hi + y.hi⟩
def minus (x y : Interval) : Interval := ⟨x.lo - y.hi, x.hi - y.lo⟩

def times (x y : Interval) : Interval :=
  ⟨min (min (x.lo * y.lo) (x.lo * y.hi)) (min (x.hi * y.lo) (x.hi * y.hi)),
   max (max (x.lo * y.lo) (x.lo * y.hi)) (max (x.hi * y.lo) (x.hi * y.hi))⟩

def absBounds (a : Interval) : Interval := ⟨max 0 (max a.lo (-a.hi)), max (-a.lo) a.hi⟩

def DI (e : Observation) : Interval := minus e.far.y e.near.y

def lineI (e : Observation) (y : Interval) : Interval :=
  plus (times (minus e.far.y y) e.near.x) (times (minus y e.near.y) e.far.x)

def heightI (r : Rect Interval) : Interval := minus r.ymax r.ymin
def areaI (r : Rect Interval) : Interval := times (heightI r) (minus r.xmax r.xmin)

def Left (e : Observation) (r : Rect Interval) : Prop :=
  (lineI e r.ymin).hi ≤ (times (DI e) r.xmin).lo ∧
  (lineI e r.ymax).hi ≤ (times (DI e) r.xmin).lo

instance (e : Observation) (r : Rect Interval) : Decidable (Left e r) := by
  unfold Left
  infer_instance

def Interior (e : Observation) (r : Rect Interval) : Prop :=
  (times (DI e) r.xmin).hi < (lineI e r.ymin).lo ∧
  (times (DI e) r.xmin).hi < (lineI e r.ymax).lo ∧
  (lineI e r.ymin).hi < (times (DI e) r.xmax).lo ∧
  (lineI e r.ymax).hi < (times (DI e) r.xmax).lo

instance (e : Observation) (r : Rect Interval) : Decidable (Interior e r) := by
  unfold Interior
  infer_instance

def Safe (e : Observation) (r : Rect Interval) : Prop := Left e r ∨ Interior e r

instance (e : Observation) (r : Rect Interval) : Decidable (Safe e r) := by
  unfold Safe
  infer_instance

def signedBounds (e : Observation) (r : Rect Interval) : Interval :=
  if Left e r then minus (const 0) (times (DI e) (areaI r))
  else times (heightI r)
    (minus (plus (lineI e r.ymin) (lineI e r.ymax)) (times (DI e) (plus r.xmin r.xmax)))

def scoreBounds (e : Observation) (k : Choice) : Interval :=
  let b := e.bed k
  absBounds (minus (signedBounds e b.outside) (if b.hasNotch then signedBounds e b.notch else const 0))

def fullAreaBounds (e : Observation) (k : Choice) : Interval :=
  let b := e.bed k
  minus (areaI b.outside) (if b.hasNotch then areaI b.notch else const 0)

def BedSafe (e : Observation) (k : Choice) : Prop :=
  Safe e (e.bed k).outside ∧ ((e.bed k).hasNotch = true → Safe e (e.bed k).notch)

instance (e : Observation) (k : Choice) : Decidable (BedSafe e k) := by
  unfold BedSafe
  infer_instance

def Separated (e : Observation) (a b : Choice) : Prop :=
  0 ≤ (scoreBounds e a).lo ∧ 0 ≤ (scoreBounds e b).lo ∧
  0 < (fullAreaBounds e a).lo ∧ 0 < (fullAreaBounds e b).lo ∧
  (scoreBounds e a).hi * (fullAreaBounds e b).hi <
  (scoreBounds e b).lo * (fullAreaBounds e a).lo

instance (e : Observation) (a b : Choice) : Decidable (Separated e a b) := by
  unfold Separated
  infer_instance

end AllotmentBisection
