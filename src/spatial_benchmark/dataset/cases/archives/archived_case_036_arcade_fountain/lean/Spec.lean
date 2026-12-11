import SpatialProofs

namespace ArcadeFountain

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

def isEast : Mark → Bool
  | .a | .b => false
  | .c | .d => true

def peer : Mark → Mark
  | .a => .b
  | .b => .a
  | .c => .d
  | .d => .c

def departure (stripeHigh lowerExitEast : Bool) : Bool :=
  xor stripeHigh lowerExitEast

structure Leg where
  dx : Nat
  dy : Nat
  floorLength : Nat

structure LegBox where
  lx : Nat
  hx : Nat
  ly : Nat
  hy : Nat
  lo : Nat
  hi : Nat

def sq (value : Nat) : Nat := value * value

def floorLengthOK (l : Leg) : Prop :=
  sq l.floorLength ≤ sq l.dx + sq l.dy ∧ sq l.dx + sq l.dy < sq (l.floorLength+1)

def boxOK (m : LegBox) : Prop :=
  sq m.lo ≤ sq m.lx + sq m.ly ∧ sq m.hx + sq m.hy < sq (m.hi+1)

def agrees (e : LegBox) (l : Leg) : Prop :=
  e.lx ≤ l.dx ∧ l.dx ≤ e.hx ∧ e.ly ≤ l.dy ∧ l.dy ≤ e.hy ∧
  boxOK e ∧ floorLengthOK l

instance (e : LegBox) (l : Leg) : Decidable (agrees e l) := by
  unfold agrees boxOK floorLengthOK
  infer_instance

def agreesAll : List LegBox → List Leg → Prop
  | [], [] => True
  | e::es, l::ls => agrees e l ∧ agreesAll es ls
  | _, _ => False

def decideAll : (es : List LegBox) → (ls : List Leg) → Decidable (agreesAll es ls)
  | [], [] => isTrue trivial
  | [], _::_ => isFalse id
  | _::_, [] => isFalse id
  | e::es, l::ls =>
    letI := decideAll es ls
    inferInstanceAs (Decidable (agrees e l ∧ agreesAll es ls))

instance (es : List LegBox) (ls : List Leg) : Decidable (agreesAll es ls) :=
  decideAll es ls

structure World where
  stripeHigh : Bool
  lowerExitEast : Bool
  legs : Mark → List Leg
  rim : Int

structure Evidence where
  stripeHigh : Bool
  lowerExitEast : Bool
  legs : Mark → List LegBox

def Admits (e : Evidence) (w : World) : Prop :=
  w.stripeHigh = e.stripeHigh ∧ w.lowerExitEast = e.lowerExitEast ∧
  ∀ choice, agreesAll (e.legs choice) (w.legs choice)

def rawLength (w : World) (choice : Mark) : Nat :=
  ((w.legs choice).map Leg.floorLength).sum

def lengthToRim (w : World) (choice : Mark) : Int :=
  (rawLength w choice : Int) - w.rim

def shortest (w : World) (choice : Mark) : Prop :=
  isEast choice = departure w.stripeHigh w.lowerExitEast ∧
  lengthToRim w choice < lengthToRim w (peer choice)

instance (w : World) (choice : Mark) : Decidable (shortest w choice) := by
  unfold shortest
  infer_instance

def upper (e : Evidence) (choice : Mark) : Nat :=
  ((e.legs choice).map LegBox.hi).sum

def lower (e : Evidence) (choice : Mark) : Nat :=
  ((e.legs choice).map LegBox.lo).sum

-- At most one submillimeter of rounding loss per edge and three millimeters
-- of native rim tessellation error at either end of the comparison.
def outruns (e : Evidence) (choice : Mark) : Prop :=
  upper e choice + (e.legs choice).length + 6 < lower e (peer choice)

instance (e : Evidence) (choice : Mark) : Decidable (outruns e choice) := by
  unfold outruns
  infer_instance

end ArcadeFountain
