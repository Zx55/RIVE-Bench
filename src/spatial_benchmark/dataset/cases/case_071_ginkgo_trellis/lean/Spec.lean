import SpatialProofs

namespace GinkgoTrellis
open SpatialProofs

inductive Mark where
  | a | b | c | d
  deriving DecidableEq, Repr

inductive BedId where
  | west | east
  deriving DecidableEq, Repr

structure Point where
  x : Int
  y : Int
  deriving Repr

structure Rectangle where
  west : Int
  east : Int
  south : Int
  north : Int
  deriving Repr

def lineNumerator (s f : Point) (y : Int) : Int :=
  s.x * (f.y - y) + f.x * (y - s.y)

def hits (s f : Point) (bed : Rectangle) : Bool :=
  let d := f.y - s.y
  let lo := lineNumerator s f bed.south
  let hi := lineNumerator s f bed.north
  decide (
    s.y ≤ bed.south ∧ bed.south ≤ bed.north ∧ bed.north ≤ f.y ∧
    bed.west * d ≤ max lo hi ∧ min lo hi ≤ bed.east * d
  )

structure World where
  start : Mark → Point
  arch : Mark → Point
  active : Mark
  beds : List Rectangle

def option (w : World) (bench : Mark) : Prop :=
  w.beds.all (fun b => !(hits (w.start bench) (w.arch w.active) b)) = true

instance (w : World) (bench : Mark) : Decidable (option w bench) := by
  unfold option
  infer_instance

/-- Source geometry uses a projective ground chart. Integer chart cells can
    conservatively contain projected subpixel points. A blocked row certifies one
    designated scan line, while a separated envelope covers the entire bed height. -/
structure PhotoWorld where
  pots : Mark → Bool × Bool
  active : Mark
  route : Mark → Mark → Int → Int → Prop
  bed : BedId → Int → Int → Prop

def intersects (w : PhotoWorld) (arch bench : Mark) (which : BedId) : Prop :=
  ∃ x y, w.route arch bench x y ∧ w.bed which x y

def photoOption (w : PhotoWorld) (bench : Mark) : Prop :=
  ¬ intersects w w.active bench .west ∧ ¬ intersects w w.active bench .east

inductive Finding where
  | left (routeX bedX bedY : Interval)
  | right (routeX bedX bedY : Interval)
  | hit (row : Int) (routeX interiorX : Interval)

def Finding.checked : Finding → Prop
  | .left trip border _ => trip.hi < border.lo
  | .right trip border _ => border.hi < trip.lo
  | .hit _ trip border => border.lo ≤ trip.lo ∧ trip.hi ≤ border.hi

instance (f : Finding) : Decidable f.checked := by
  cases f <;> unfold Finding.checked <;> infer_instance

def Finding.blocked : Finding → Bool
  | .hit _ _ _ => true
  | _ => false

def Finding.fits
    (w : PhotoWorld) (arch bench : Mark) (which : BedId) : Finding → Prop
  | .left routeX bedX bedY | .right routeX bedX bedY =>
      (∀ x y, w.route arch bench x y → bedY.Contains y → routeX.Contains x) ∧
      (∀ x y, w.bed which x y → bedY.Contains y ∧ bedX.Contains x)
  | .hit row routeX innerX =>
      (∃ x, w.route arch bench x row ∧ routeX.Contains x) ∧
      (∀ x, innerX.Contains x → w.bed which x row)

structure Evidence where
  pots : Mark → Bool × Bool
  leftPot : Bool
  rightPot : Bool
  measuredArch : Mark
  findings : Mark → BedId → Finding

def Admits (e : Evidence) (w : PhotoWorld) : Prop :=
  w.pots = e.pots ∧
  (w.pots w.active).1 = e.leftPot ∧
  (w.pots w.active).2 = e.rightPot ∧
  ∀ seat bed, (e.findings seat bed).fits w e.measuredArch seat bed

def pairMatches (e : Evidence) (arch : Mark) : Prop :=
  (e.pots arch).1 = e.leftPot ∧ (e.pots arch).2 = e.rightPot

instance (e : Evidence) (arch : Mark) : Decidable (pairMatches e arch) := by
  unfold pairMatches
  infer_instance

def supported (e : Evidence) (bench : Mark) : Prop :=
  (e.findings bench .west).blocked = false ∧
  (e.findings bench .east).blocked = false

instance (e : Evidence) (bench : Mark) : Decidable (supported e bench) := by
  unfold supported
  infer_instance

end GinkgoTrellis
