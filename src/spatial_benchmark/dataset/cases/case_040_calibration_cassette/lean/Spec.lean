import SpatialProofs

namespace CalibrationCassette

structure Band where
  lo : Int
  hi : Int
  deriving DecidableEq, Repr

def Band.contains (b : Band) (den value : Int) : Prop :=
  b.lo * den ≤ value ∧ value ≤ b.hi * den

abbrev Coord := Fin 3 → Int

abbrev PointBands := Fin 3 → Band

abbrev Passage := Fin 2 → Coord

abbrev PassageBands := Fin 2 → PointBands

def mixing (s k x y : Int) : Int := (k-s)*x + s*y

def delta (line : Passage) (sphere : Coord) (s k : Int) (axis : Fin 3) : Int :=
  mixing s k (line 0 axis-sphere axis) (line 1 axis-sphere axis)

def squaredNorm (point : Coord) : Int :=
  point 0 * point 0 + point 1 * point 1 + point 2 * point 2

def safe (line : Passage) (sphere : Coord) (radius : Int) : Prop :=
  ∀ s k : Int, 0 < k → 0 ≤ s → s ≤ k →
  (k * radius) * (k * radius) < squaredNorm (delta line sphere s k)

def clears (line : Passage) (spheres : Fin 6 → Coord) (radius : Int) : Prop :=
  ∀ sphere, safe line (spheres sphere) radius

def boxesContain (expected : PassageBands) (line : Passage) (den : Int) : Prop :=
  ∀ endpoint axis, (expected endpoint axis).contains den (line endpoint axis)

def ballContains (expected : PointBands) (s : Coord) (den : Int) : Prop :=
  ∀ axis, (expected axis).contains den (s axis)

instance (b : Band) (den v : Int) : Decidable (b.contains den v) := by
  unfold Band.contains
  infer_instance

instance (line : PassageBands) (actual : Passage) (den : Int) :
  Decidable (boxesContain line actual den) := by
  unfold boxesContain
  infer_instance

instance (sphere : PointBands) (actual : Coord) (den : Int) :
  Decidable (ballContains sphere actual den) := by
  unfold ballContains
  infer_instance

/-- An indexed exact cover of the visible projection chart pairs. -/
abbrev Cell := Fin 4 × Fin 4 × Fin 4

def pairwiseDistinct [DecidableEq α] (items : Fin 6 → α) : Prop :=
  ∀ i j, items i = items j → i = j

instance [DecidableEq α] (items : Fin 6 → α) : Decidable (pairwiseDistinct items) := by
  unfold pairwiseDistinct
  infer_instance

def planePairs (cell : Cell) : List (Fin 4 × Fin 4) :=
  [(cell.1, cell.2.1), (cell.1, cell.2.2), (cell.2.1, cell.2.2)]

def observes (films : Fin 3 → List (Fin 4 × Fin 4)) (cell : Cell) : Prop :=
  ∀ view, (planePairs cell)[view.val]! ∈ films view

instance (films : Fin 3 → List (Fin 4 × Fin 4)) (cell : Cell) : Decidable (observes films cell) := by
  unfold observes
  infer_instance

def selects (mask candidate : Nat) : Bool :=
  mask.testBit candidate

def chosen (cells : List Cell) (mask : Nat) : List Cell :=
  (List.range cells.length).filterMap (fun i => if selects mask i then cells[i]? else none)

def exactCover (films : Fin 3 → List (Fin 4 × Fin 4)) (cells : List Cell) (mask : Nat) : Prop :=
  (chosen cells mask).length = 6 ∧
  ∀ view, ∀ a b : Fin 4,
    (chosen cells mask).any (fun cell => (planePairs cell)[view.val]! == (a,b)) = true ↔ (a,b) ∈ films view

instance (films : Fin 3 → List (Fin 4 × Fin 4)) (cells : List Cell) (mask : Nat) :
  Decidable (exactCover films cells mask) := by
  unfold exactCover
  infer_instance


def positionLower (a b : Band) : Int := a.lo - b.hi

def positionUpper (a b : Band) : Int := a.hi - b.lo

def sectionLower (a b c : Band) (j q : Int) : Prop :=
  16*q ≤ mixing j 16 (positionLower a c) (positionLower b c) ∧
  16*q ≤ mixing (j+1) 16 (positionLower a c) (positionLower b c)

def certGap (a b c : Band) (j q : Int) : Prop :=
  0 ≤ q ∧ (q = 0 ∨ sectionLower a b c j q ∨
    (16*q ≤ mixing j 16 (positionLower c a) (positionLower c b) ∧
     16*q ≤ mixing (j+1) 16 (positionLower c a) (positionLower c b)))

instance (a b c : Band) (j q : Int) : Decidable (certGap a b c j q) := by
  unfold certGap sectionLower
  infer_instance

def certCap (a b c : Band) (s k q : Int) : Prop :=
  0 ≤ q ∧
  -k*q ≤ mixing s k (positionLower a c) (positionLower b c) ∧
  mixing s k (positionUpper a c) (positionUpper b c) ≤ k*q

instance (a b c : Band) (s k q : Int) : Decidable (certCap a b c s k q) := by
  unfold certCap
  infer_instance

def clearCertificate (line : PassageBands) (spheres : Fin 6 → PointBands)
    (radius : Band) (gaps : Fin 6 → Fin 16 → Coord) : Prop :=
  ∀ i j, (∀ axis, certGap (line 0 axis) (line 1 axis) (spheres i axis) (Int.ofNat j.val) (gaps i j axis)) ∧
     radius.hi*radius.hi < squaredNorm (gaps i j)

instance (line : PassageBands) (spheres : Fin 6 → PointBands)
    (radius : Band) (gaps : Fin 6 → Fin 16 → Coord) :
    Decidable (clearCertificate line spheres radius gaps) := by
  unfold clearCertificate
  infer_instance

def hitCertificate (line : PassageBands) (sphere : PointBands) (radius : Band)
    (s k : Int) (caps : Coord) : Prop :=
  (∀ axis, certCap (line 0 axis) (line 1 axis) (sphere axis) s k (caps axis)) ∧
  squaredNorm caps < radius.lo*radius.lo

instance (line : PassageBands) (sphere : PointBands) (radius : Band)
    (s k : Int) (caps : Coord) :
    Decidable (hitCertificate line sphere radius s k caps) := by
  unfold hitCertificate
  infer_instance

structure World where
  scale : Int
  mask : Nat
  spheres : Fin 6 → Coord
  lines : Fin 4 → Passage
  radiusSum : Int

structure Evidence where
  films : Fin 3 → List (Fin 4 × Fin 4)
  candidates : List Cell
  bands : Fin 3 → Fin 4 → Band
  lines : Fin 4 → PassageBands
  radiusSum : Band

def centerBox (e : Evidence) (mask : Nat) (i : Fin 6) : PointBands :=
  let cell := ((chosen e.candidates mask)[i.val]?).getD (0,0,0)
  fun j => if j = 0 then e.bands j cell.1 else if j = 1 then e.bands j cell.2.1 else e.bands j cell.2.2

structure Admits (e : Evidence) (w : World) : Prop where
  positive : 0 < w.scale
  maskRange : w.mask < 2^e.candidates.length
  imageCover : exactCover e.films e.candidates w.mask
  sphereBoxes : ∀ i, ballContains (centerBox e w.mask i) (w.spheres i) w.scale
  lineBoxes : ∀ p, boxesContain (e.lines p) (w.lines p) w.scale
  radiusBand : e.radiusSum.contains w.scale w.radiusSum
  radiusPositive : 0 ≤ w.radiusSum

end CalibrationCassette
