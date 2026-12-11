import SpatialProofs

namespace WaterTransfer

open SpatialProofs (Interval)

inductive Feed where
  | triangle | ring
  deriving DecidableEq

inductive Outlet where
  | a | b | c | d
  deriving DecidableEq

structure Face (α : Type) where
  red : α
  green : α
  blue : α
  yellow : α
  deriving DecidableEq

abbrev Face.at (p : Face α) : Outlet → α
  | .a => p.red
  | .b => p.green
  | .c => p.blue
  | .d => p.yellow

structure World where
  triangle : Int
  ring : Int
  feed : Feed
  receiver : Int
  junction : Int
  ambientHead : Int
  ports : Face Int
  radius : Int

abbrev Supply (w : World) : Int :=
  match w.feed with
  | .triangle => w.triangle
  | .ring => w.ring

-- Pressure is expressed in water-column head. Both gas spaces are vented to
-- the same ambient pressure. Balance concerns a continuous, full water path.
abbrev Balanced (w : World) : Prop :=
  w.ambientHead + Supply w - w.junction = w.ambientHead + w.receiver - w.junction

abbrev Equilibrium (w : World) : Prop :=
  Balanced w ∧ w.junction < Supply w ∧ w.junction < w.receiver

abbrev Wet (w : World) (p : Outlet) : Prop := w.ports.at p + w.radius < w.receiver

abbrev WinsAgainst (w : World) (p other : Outlet) : Prop :=
  p = other ∨ ¬ Wet w other ∨ w.ports.at other < w.ports.at p

abbrev HighestWet (w : World) (p : Outlet) : Prop :=
  Wet w p ∧ WinsAgainst w p .a ∧ WinsAgainst w p .b ∧
    WinsAgainst w p .c ∧ WinsAgainst w p .d

structure Evidence where
  triangle : Interval
  ring : Interval
  feed : Feed
  ports : Face Interval
  radius : Interval

abbrev ObservedSupply (e : Evidence) : Interval :=
  match e.feed with
  | .triangle => e.triangle
  | .ring => e.ring

structure Admissible (e : Evidence) (w : World) : Prop where
  triangle : e.triangle.Contains w.triangle
  ring : e.ring.Contains w.ring
  active : w.feed = e.feed
  seen : ∀ p, (e.ports.at p).Contains (w.ports.at p)
  radius : e.radius.Contains w.radius
  resting : Equilibrium w

abbrev GuaranteedWet (e : Evidence) (p : Outlet) : Prop :=
  (e.ports.at p).hi + e.radius.hi < (ObservedSupply e).lo

abbrev GuaranteedUnwet (e : Evidence) (p : Outlet) : Prop :=
  (ObservedSupply e).hi ≤ (e.ports.at p).lo + e.radius.lo

abbrev SourceWinsAgainst (e : Evidence) (p other : Outlet) : Prop :=
  p = other ∨ GuaranteedUnwet e other ∨ (e.ports.at other).hi < (e.ports.at p).lo

abbrev SourceBest (e : Evidence) (p : Outlet) : Prop :=
  GuaranteedWet e p ∧ SourceWinsAgainst e p .a ∧ SourceWinsAgainst e p .b ∧
    SourceWinsAgainst e p .c ∧ SourceWinsAgainst e p .d

end WaterTransfer
