import SpatialProofs

namespace PlinthRack
open SpatialProofs (Interval)

abbrev Point := Int × Int
abbrev Pins := Point × Point

structure World where
  topLeft : Int
  topRight : Int
  lower : List Int
  sockets : List Pins
  gauges : List Pins
  radialClearance2 : Int
  pinDepth : Int
  socketDepth : Int

def tray : Int := 1710
def pedestal : Int := 621

def reached (w : World) : Option Nat :=
  let l := w.topLeft == tray
  let r := w.topRight == tray
  if l == r then none
  else
    let pair := if l then (0, 1) else (2, 3)
    let first := w.lower[pair.1]? == some pedestal
    let second := w.lower[pair.2]? == some pedestal
    if first == second then none
    else some (if first then pair.1 else pair.2)

def squared (p q : Point) : Int :=
  (p.1 - q.1) * (p.1 - q.1) + (p.2 - q.2) * (p.2 - q.2)

def bottleneck (p q : Pins) : Int :=
  min (max (squared p.1 q.1) (squared p.2 q.2))
      (max (squared p.1 q.2) (squared p.2 q.1))

def mismatch (w : World) (option : Nat) : Option Int := do
  let selected ← reached w
  let holes ← w.sockets[selected]?
  let pins ← w.gauges[option]?
  pure (bottleneck pins holes)

def Seats (w : World) (option : Nat) : Prop :=
  (do
    let d ← mismatch w option
    pure (decide (d ≤ w.radialClearance2 ∧ w.pinDepth ≤ w.socketDepth))).getD false = true

instance (w : World) (option : Nat) : Decidable (Seats w option) := inferInstanceAs (Decidable (_ = _))

structure ContactReading where
  first : Interval
  second : Interval
  circle : Interval
  square : Interval
  diamond : Interval
  triangle : Interval

def choicesFromGap (face openGap : Int) (reading : Interval) : List Int :=
  [face, face-openGap].filter fun h => reading.lo ≤ face-h && face-h ≤ reading.hi

def ContactAdmissible (c : ContactReading) (w : World) : Prop :=
  w.topLeft ∈ choicesFromGap tray 170 c.first ∧
  w.topRight ∈ choicesFromGap tray 170 c.second ∧
  ∃ a b d t, w.lower = [a,b,d,t] ∧
    a ∈ choicesFromGap pedestal 164 c.circle ∧
    b ∈ choicesFromGap pedestal 164 c.square ∧
    d ∈ choicesFromGap pedestal 164 c.diamond ∧
    t ∈ choicesFromGap pedestal 164 c.triangle

structure FitReading where
  mismatch2 : Interval
  clearance2 : Interval

def FitAdmissible (e : FitReading) (w : World) (option : Nat) : Prop :=
  ∃ d, mismatch w option = some d ∧ e.mismatch2.Contains d ∧
    e.clearance2.Contains w.radialClearance2 ∧ w.pinDepth ≤ w.socketDepth

def topSignature (w : World) : Int × Int := (w.topLeft, w.topRight)
def lowerSignature (w : World) : List Int := w.lower
def plateSignature (w : World) : List Pins := w.sockets
def gaugeSignature (w : World) : List Pins := w.gauges

end PlinthRack
