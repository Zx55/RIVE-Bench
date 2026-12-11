import SpatialProofs

namespace CafeStack

open SpatialProofs

abbrev Site := Fin 4

structure Pair (α : Type) where
  nearLo : α
  nearHi : α
  farLo : α
  farHi : α

structure Basket (α : Type) where
  slots : Pair α
  rim : α
  floor : α

structure Scene (α : Type) where
  feet : Pair α
  baskets : Site → Basket α
  carrier : α
  ledge : α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def Within (f s : Pair Int) : Prop :=
  s.nearLo ≤ f.nearLo ∧ f.nearHi ≤ s.nearHi ∧
  s.farLo ≤ f.farLo ∧ f.farHi ≤ s.farHi

instance (f s : Pair Int) : Decidable (Within f s) := by
  unfold Within
  infer_instance

def supportHeight (world : World) (site : Site) : Int :=
  let basket := world.baskets site
  if Within world.feet basket.slots then basket.floor else basket.rim

def Overtops (world : World) (site : Site) : Prop :=
  world.ledge < supportHeight world site + world.carrier

instance (w : World) (k : Site) : Decidable (Overtops w k) := by
  unfold Overtops
  infer_instance

def PairFits (o : Pair Interval) (w : Pair Int) : Prop :=
  o.nearLo.Contains w.nearLo ∧ o.nearHi.Contains w.nearHi ∧
  o.farLo.Contains w.farLo ∧ o.farHi.Contains w.farHi

def HeightsFit (o : Observation) (w : World) : Prop :=
  o.carrier.Contains w.carrier ∧ o.ledge.Contains w.ledge ∧
  ∀ k, (o.baskets k).rim.Contains (w.baskets k).rim ∧ (o.baskets k).floor.Contains (w.baskets k).floor

def SlotsFit (o : Observation) (w : World) : Prop :=
  ∀ k, PairFits (o.baskets k).slots (w.baskets k).slots

def Admits (o : Observation) (w : World) : Prop :=
  PairFits o.feet w.feet ∧ SlotsFit o w ∧ HeightsFit o w

def ContainedBands (f s : Pair Interval) : Prop :=
  s.nearLo.hi ≤ f.nearLo.lo ∧ f.nearHi.hi ≤ s.nearHi.lo ∧
  s.farLo.hi ≤ f.farLo.lo ∧ f.farHi.hi ≤ s.farHi.lo

def OutsideNear (f s : Pair Interval) : Prop :=
  f.nearLo.hi ≤ f.nearHi.lo ∧
  (f.nearHi.hi < s.nearLo.lo ∨ s.nearHi.hi < f.nearLo.lo)

instance (f s : Pair Interval) : Decidable (ContainedBands f s) := by
  unfold ContainedBands
  infer_instance

instance (f s : Pair Interval) : Decidable (OutsideNear f s) := by
  unfold OutsideNear
  infer_instance

end CafeStack
