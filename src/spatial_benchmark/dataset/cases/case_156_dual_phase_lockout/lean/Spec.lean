import SpatialProofs

namespace DualLockout

inductive Drum where
  | a | b | c | d
deriving DecidableEq

-- Units are milli-pitches or milli-ticks and all gates share the same drive zero.
structure Machine where
  stop : Int
  rearFit : Int
  Astrike : Int
  Aopen : Int
  Aclose : Int
  Afront : Int
  Arear : Int
  Bstrike : Int
  Bopen : Int
  Bclose : Int
  Bfront : Int
  Brear : Int
  Cstrike : Int
  Copen : Int
  Cclose : Int
  Cfront : Int
  Crear : Int
  Dstrike : Int
  Dopen : Int
  Dclose : Int
  Dfront : Int
  Drear : Int

structure State where
  gA0 : Int
  gA1 : Int
  gA2 : Int
  gA3 : Int
  gA4 : Int
  gA5 : Int
  gB0 : Int
  gB1 : Int
  gB2 : Int
  gB3 : Int
  gB4 : Int
  gB5 : Int
  gC0 : Int
  gC1 : Int
  gC2 : Int
  gC3 : Int
  gC4 : Int
  gC5 : Int
  gD0 : Int
  gD1 : Int
  gD2 : Int
  gD3 : Int
  gD4 : Int
  gD5 : Int
deriving DecidableEq

def phaseDistance (steps : Int) : Int :=
  let phase := steps % 16000
  min phase (16000 - phase)

def strikeTime (first : Int) (event : Nat) : Int := first / 2 + 8000 * event

def eventMargin (machine : Machine) (drum : Drum) (event : Nat) : Int :=
  let (first, opening, closing, front, rear) := match drum with
    | .a => (machine.Astrike, machine.Aopen, machine.Aclose, machine.Afront, machine.Arear)
    | .b => (machine.Bstrike, machine.Bopen, machine.Bclose, machine.Bfront, machine.Brear)
    | .c => (machine.Cstrike, machine.Copen, machine.Cclose, machine.Cfront, machine.Crear)
    | .d => (machine.Dstrike, machine.Dopen, machine.Dclose, machine.Dfront, machine.Drear)
  let t := strikeTime first event
  let nearFront := phaseDistance (3 * t - front) - 1000
  let nearRear := phaseDistance (3 * t - rear - machine.rearFit) - 1000
  min (t - opening + 1)
    (min (closing - t + 1) (min (machine.stop - t) (min nearFront nearRear)))

-- At an included boundary a closed tray endpoint is still usable, so its
-- integer comparison adds one. Both physical lockouts and the stop are strict.
def events (machine : Machine) : State :=
  ⟨  eventMargin machine .a 0, eventMargin machine .a 1, eventMargin machine .a 2, eventMargin machine .a 3, eventMargin machine .a 4, eventMargin machine .a 5,
  eventMargin machine .b 0, eventMargin machine .b 1, eventMargin machine .b 2, eventMargin machine .b 3, eventMargin machine .b 4, eventMargin machine .b 5,
  eventMargin machine .c 0, eventMargin machine .c 1, eventMargin machine .c 2, eventMargin machine .c 3, eventMargin machine .c 4, eventMargin machine .c 5,
  eventMargin machine .d 0, eventMargin machine .d 1, eventMargin machine .d 2, eventMargin machine .d 3, eventMargin machine .d 4, eventMargin machine .d 5⟩

def clearCount : List Int → Nat
  | [] => 0
  | margin :: rest => (if 0 < margin then 1 else 0) + clearCount rest

def candidateMargins (state : State) : Drum → List Int
  | .a => [state.gA0, state.gA1, state.gA2, state.gA3, state.gA4, state.gA5]
  | .b => [state.gB0, state.gB1, state.gB2, state.gB3, state.gB4, state.gB5]
  | .c => [state.gC0, state.gC1, state.gC2, state.gC3, state.gC4, state.gC5]
  | .d => [state.gD0, state.gD1, state.gD2, state.gD3, state.gD4, state.gD5]

def passes (state : State) (drum : Drum) : Prop :=
  clearCount (candidateMargins state drum) = 2

instance (state : State) (drum : Drum) : Decidable (passes state drum) := by
  unfold passes
  infer_instance

theorem exhausted (first stop : Int) (event : Nat) (nonnegative : 0 ≤ first)
    (stopBound : stop < 48000) (within : strikeTime first event < stop) :
    event < 6 := by
  unfold strikeTime at within
  omega

end DualLockout
