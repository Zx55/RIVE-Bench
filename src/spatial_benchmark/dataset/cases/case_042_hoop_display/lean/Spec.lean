import SpatialProofs

namespace HoopDisplay

structure Span where
  lo : Int
  hi : Int
  deriving DecidableEq

structure Brass where
  x : Span
  y : Span
  z : Int

structure Upright where
  alongX : Bool
  offset : Int
  extent : Span
  z : Span

structure World where
  den : Int
  lower : Brass
  upper : Brass
  tiedUpper : Bool
  rings : Fin 4 → Upright

def selected (w : World) : Brass := if w.tiedUpper then w.upper else w.lower

def inside (r : Span) (p : Int) : Bool := decide (r.lo < p ∧ p < r.hi)

def axial (h : Brass) (v : Upright) : Span := if v.alongX then h.x else h.y

def crosswise (h : Brass) (v : Upright) : Span := if v.alongX then h.y else h.x

def pierce (h : Brass) (v : Upright) : Bool :=
  inside v.z h.z && inside (crosswise h v) v.offset

-- Perpendicular convex wire loops are linked when the intervals cut by
-- their two filled interiors have interlaced endpoints on the common axis.
-- This is the exactly-one-piercing criterion under the separated bands.
def linked (h : Brass) (v : Upright) : Bool :=
  pierce h v && (inside (axial h v) v.extent.lo ^^ inside (axial h v) v.extent.hi)

def answer (w : World) (i : Fin 4) : Prop := linked (selected w) (w.rings i) = true

instance (w : World) (i : Fin 4) : Decidable (answer w i) :=
  inferInstanceAs (Decidable (linked (selected w) (w.rings i) = true))

def Band := Span

def Band.fit (b : Band) (d p : Int) : Prop := b.lo*d ≤ p ∧ p ≤ b.hi*d

instance (b : Band) (d p : Int) : Decidable (b.fit d p) :=
  inferInstanceAs (Decidable (b.lo*d ≤ p ∧ p ≤ b.hi*d))

structure SpanBand where
  lo : Band
  hi : Band

def SpanBand.fit (a : SpanBand) (d : Int) (b : Span) : Prop :=
  a.lo.fit d b.lo ∧ a.hi.fit d b.hi

instance (a : SpanBand) (d : Int) (b : Span) : Decidable (a.fit d b) :=
  inferInstanceAs (Decidable (a.lo.fit d b.lo ∧ a.hi.fit d b.hi))

structure BrassBand where
  x : SpanBand
  y : SpanBand
  z : Band

def BrassBand.fit (a : BrassBand) (d : Int) (b : Brass) : Prop :=
  a.x.fit d b.x ∧ a.y.fit d b.y ∧ a.z.fit d b.z

instance (a : BrassBand) (d : Int) (b : Brass) : Decidable (a.fit d b) :=
  inferInstanceAs (Decidable (a.x.fit d b.x ∧ a.y.fit d b.y ∧ a.z.fit d b.z))

structure UprightBand where
  alongX : Bool
  offset : Band
  extent : SpanBand
  z : SpanBand

def UprightBand.fit (a : UprightBand) (d : Int) (b : Upright) : Prop :=
  a.alongX = b.alongX ∧ a.offset.fit d b.offset ∧ a.extent.fit d b.extent ∧ a.z.fit d b.z

instance (a : UprightBand) (d : Int) (b : Upright) : Decidable (a.fit d b) :=
  inferInstanceAs (Decidable (a.alongX = b.alongX ∧ a.offset.fit d b.offset ∧ a.extent.fit d b.extent ∧ a.z.fit d b.z))

structure Evidence where
  lower : BrassBand
  upper : BrassBand
  tiedUpper : Bool
  rings : Fin 4 → UprightBand

def chart (e : Evidence) : BrassBand := if e.tiedUpper then e.upper else e.lower

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ e.tiedUpper = w.tiedUpper ∧ e.lower.fit w.den w.lower ∧
  e.upper.fit w.den w.upper ∧ ∀ i, (e.rings i).fit w.den (w.rings i)

def constraint (a : SpanBand) (b : Band) (value : Bool) : Prop :=
  if value then a.lo.hi < b.lo ∧ b.hi < a.hi.lo
  else b.hi < a.lo.lo ∨ a.hi.hi < b.lo

instance (a : SpanBand) (b : Band) (value : Bool) : Decidable (constraint a b value) := by
  unfold constraint
  split <;> infer_instance

structure Signs where
  height : Bool
  cross : Bool
  first : Bool
  second : Bool

def Signs.verdict (s : Signs) : Bool := s.height && s.cross && (s.first ^^ s.second)

def Bounds (h : BrassBand) (v : UprightBand) (s : Signs) : Prop :=
  let a := if v.alongX then h.x else h.y
  let b := if v.alongX then h.y else h.x
  constraint v.z h.z s.height ∧ constraint b v.offset s.cross ∧
    constraint a v.extent.lo s.first ∧ constraint a v.extent.hi s.second

instance (h : BrassBand) (v : UprightBand) (s : Signs) : Decidable (Bounds h v s) := by
  unfold Bounds
  infer_instance

def single (v : Int) : Span := ⟨v,v⟩

def quad (x y z : Span) : Fin 3 → Span := fun i => #v[x,y,z].get i

abbrev Rod := Fin 3 → Span

def strips (u v : Span) : List (Span × Span) :=
  [(u,single v.lo),(u,single v.hi),(single u.lo,v),(single u.hi,v)]

def brassRods (b : Brass) : List Rod :=
  (strips b.x b.y).map fun (x,y) => quad x y (single b.z)

def standingRods (v : Upright) : List Rod :=
  (strips v.extent v.z).map fun (a,z) =>
    if v.alongX then quad a (single v.offset) z else quad (single v.offset) a z

def gap (a b : Span) : Int := max (max (a.lo-b.hi) (b.lo-a.hi)) 0

def gapSq (a b : Rod) : Int :=
  let delta i := gap (a i) (b i)
  delta 0 * delta 0 + delta 1 * delta 1 + delta 2 * delta 2

def separated (margin : Int) (a b : List Rod) : Bool :=
  a.all fun r => b.all fun s => decide (margin*margin < gapSq r s)

def checkPairs (margin : Int) : List (List Rod) → Bool
  | [] => true
  | group::rest => rest.all (separated margin group) && checkPairs margin rest

def separatedWorld (w : World) : Bool :=
  -- 1.75 mm wire radius + < 2 mm per rounded centerline on both sides.
  let margin := 7500*w.den
  checkPairs margin ([brassRods w.lower, brassRods w.upper] ++
    [0,1,2,3].map (fun i => standingRods (w.rings i)))

def envelope (span : SpanBand) : Span := ⟨span.lo.lo, span.hi.hi⟩

def envelopeRods (u v : SpanBand) : List (Span × Span) :=
  [(envelope u,v.lo),(envelope u,v.hi),(u.lo,envelope v),(u.hi,envelope v)]

def brassEnvelopes (b : BrassBand) : List Rod :=
  (envelopeRods b.x b.y).map fun (x,y) => quad x y b.z

def standingEnvelopes (b : UprightBand) : List Rod :=
  (envelopeRods b.extent b.z).map fun (a,z) =>
    if b.alongX then quad a b.offset z else quad b.offset a z

def separatedEvidence (e : Evidence) : Bool :=
  checkPairs 7500 ([brassEnvelopes e.lower, brassEnvelopes e.upper] ++
    [0,1,2,3].map (fun i => standingEnvelopes (e.rings i)))

def interlaces (a b : Span) : Prop :=
  (a.lo < b.lo ∧ b.lo < a.hi ∧ a.hi < b.hi) ∨
  (b.lo < a.lo ∧ a.lo < b.hi ∧ b.hi < a.hi)

end HoopDisplay
