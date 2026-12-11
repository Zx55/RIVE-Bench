import SpatialProofs

namespace InstrumentRoutes

structure ProbePoint where
  x : Int
  y : Int
  deriving Repr

structure PadFootprint where
  left : Int
  right : Int
  lower : Int
  upper : Int
  deriving Repr

def PadFootprint.contacts (p : PadFootprint) (q : ProbePoint) : Prop :=
  p.left < q.x ∧ q.x < p.right ∧ p.lower < q.y ∧ q.y < p.upper

instance contactsDecidable (p : PadFootprint) (q : ProbePoint) : Decidable (p.contacts q) :=
  show Decidable (p.left < q.x ∧ q.x < p.right ∧ p.lower < q.y ∧ q.y < p.upper) from
    inferInstance

inductive ProbePick where
  | a | b | c | d
  deriving DecidableEq, Repr

def ProbePick.west : ProbePick → Bool
  | .a | .b => true
  | _ => false

def reframe (rightScreen : Bool) (p : ProbePoint) : ProbePoint :=
  if rightScreen then p else ⟨-p.x, -p.y⟩

structure InstrumentTravel where
  swapIntake : Bool
  swapFirst : Bool
  swapSecond : Bool
  swapFork : Bool
  westRight : Bool
  eastRight : Bool
  deriving DecidableEq

/-- Listing each stage's two carriers in the reference order, true reverses their match. -/
def prior (crossed : Bool) (side : Bool) : Bool :=
  if crossed then !side else side

def InstrumentTravel.kitAt (r : InstrumentTravel) (east : Bool) : Bool :=
  prior r.swapIntake (prior r.swapFirst (prior r.swapSecond (prior r.swapFork east)))

def InstrumentTravel.frame (r : InstrumentTravel) (p : ProbePick) : Bool :=
  if p.west then r.westRight else r.eastRight

structure SurveyWorld where
  travel : InstrumentTravel
  pad : Bool → PadFootprint
  probes : ProbePick → ProbePoint

def SurveyWorld.contact (s : SurveyWorld) (p : ProbePick) : Prop :=
  (s.pad (s.travel.kitAt (!p.west))).contacts (reframe (s.travel.frame p) (s.probes p))

instance contactDecidable (s : SurveyWorld) (p : ProbePick) : Decidable (s.contact p) :=
  show Decidable ((s.pad (s.travel.kitAt (!p.west))).contacts
    (reframe (s.travel.frame p) (s.probes p))) from inferInstance

def SurveyWorld.selected (s : SurveyWorld) : List ProbePick :=
  [.a, .b, .c, .d].filter (fun p => decide (s.contact p))

structure AxisBand where
  lo : Int
  hi : Int

structure ProbeReading where
  x : AxisBand
  y : AxisBand

structure PadReading where
  left : AxisBand
  right : AxisBand
  lower : AxisBand
  upper : AxisBand

def AxisBand.contains (a : AxisBand) (q : Int) : Prop :=
  a.lo ≤ q ∧ q ≤ a.hi

instance axisContainsDecidable (a : AxisBand) (q : Int) : Decidable (a.contains q) :=
  show Decidable (a.lo ≤ q ∧ q ≤ a.hi) from inferInstance

def PadReading.matches (e : PadReading) (p : PadFootprint) : Prop :=
  e.left.contains p.left ∧ e.right.contains p.right ∧
    e.lower.contains p.lower ∧ e.upper.contains p.upper

def ProbeReading.matches (e : ProbeReading) (p : ProbePoint) : Prop :=
  e.x.contains p.x ∧ e.y.contains p.y

instance padReadingDecidable (e : PadReading) (p : PadFootprint) : Decidable (e.matches p) :=
  show Decidable (e.left.contains p.left ∧ e.right.contains p.right ∧
    e.lower.contains p.lower ∧ e.upper.contains p.upper) from inferInstance

instance probeReadingDecidable (e : ProbeReading) (p : ProbePoint) : Decidable (e.matches p) :=
  show Decidable (e.x.contains p.x ∧ e.y.contains p.y) from inferInstance

structure SurveyEvidence where
  travel : InstrumentTravel
  pad : Bool → PadReading
  probe : ProbePick → ProbeReading

def SurveyEvidence.admits (e : SurveyEvidence) (s : SurveyWorld) : Prop :=
  s.travel = e.travel ∧ (∀ side, (e.pad side).matches (s.pad side)) ∧
    ∀ p, (e.probe p).matches (reframe (s.travel.frame p) (s.probes p))

def insideAll (p : PadReading) (q : ProbeReading) : Prop :=
  p.left.hi < q.x.lo ∧ q.x.hi < p.right.lo ∧
    p.lower.hi < q.y.lo ∧ q.y.hi < p.upper.lo

instance insideDecidable (p : PadReading) (q : ProbeReading) : Decidable (insideAll p q) :=
  show Decidable (p.left.hi < q.x.lo ∧ q.x.hi < p.right.lo ∧
    p.lower.hi < q.y.lo ∧ q.y.hi < p.upper.lo) from inferInstance

def outsideAll (p : PadReading) (q : ProbeReading) : Prop :=
  q.x.hi < p.left.lo ∨ p.right.hi < q.x.lo ∨
    q.y.hi < p.lower.lo ∨ p.upper.hi < q.y.lo

instance outsideDecidable (p : PadReading) (q : ProbeReading) : Decidable (outsideAll p q) :=
  show Decidable (q.x.hi < p.left.lo ∨ p.right.hi < q.x.lo ∨
    q.y.hi < p.lower.lo ∨ p.upper.hi < q.y.lo) from inferInstance

end InstrumentRoutes
