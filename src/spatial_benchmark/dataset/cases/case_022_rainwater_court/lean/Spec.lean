import SpatialProofs

namespace RainwaterCourt

open SpatialProofs (Interval)

inductive Mouth where
  | a | b | c | d
  deriving DecidableEq

structure Routes where
  service : Bool
  crossing : Bool
  shed : Bool
  deriving DecidableEq

abbrev Supplies (routes : Routes) (receiver : Bool) : Bool :=
  Bool.xor (Bool.xor (Bool.xor receiver routes.shed) routes.crossing) routes.service

abbrev Receiver : Mouth → Bool
  | .a | .d => true
  | .b | .c => false

structure World where
  routes : Routes
  upperDatum : Int
  lowerDatum : Int
  source : Bool → Int
  surface : Bool → Int
  rim : Mouth → Int
  ambient : Int
  highestBore : Int
  sourceVent : Int
  receiverVent : Int
  portsClosed : Bool

-- Each symbol is an integer numerator over a common positive denominator.
-- The pressure balance is expressed in height-equivalent water column head.
abbrev Balanced (w : World) (r : Bool) : Prop :=
  w.ambient + w.upperDatum + w.source (Supplies w.routes r) - w.highestBore =
    w.ambient + w.lowerDatum + w.surface r - w.highestBore

abbrev FilledAndVented (w : World) (r : Bool) : Prop :=
  w.highestBore < w.upperDatum + w.source (Supplies w.routes r) ∧
  w.highestBore < w.lowerDatum + w.surface r ∧
  w.source (Supplies w.routes r) < w.sourceVent ∧ w.surface r < w.receiverVent

abbrev WholeBelow (w : World) (p : Mouth) : Prop := w.rim p < w.surface (Receiver p)

structure Evidence where
  routes : Routes
  delta : Interval
  sources : Bool → Interval
  rims : Mouth → Interval

abbrev ScaledContains (i : Interval) (n d : Int) : Prop :=
  i.lo * d ≤ n ∧ n ≤ i.hi * d

structure Admits (e : Evidence) (w : World) (d : Int) : Prop where
  positive : 0 < d
  route : w.routes = e.routes
  difference : ScaledContains e.delta (w.upperDatum - w.lowerDatum) d
  source : ∀ r, ScaledContains (e.sources r) (w.source r) d
  rim : ∀ p, ScaledContains (e.rims p) (w.rim p) d
  pressure : ∀ r, Balanced w r
  filled : ∀ r, FilledAndVented w r
  closed : w.portsClosed = true

abbrev GuaranteedWaterOver (e : Evidence) (p : Mouth) : Prop :=
  (e.rims p).hi < (e.sources (Supplies e.routes (Receiver p))).lo + e.delta.lo

abbrev GuaranteedRimOutside (e : Evidence) (p : Mouth) : Prop :=
  (e.sources (Supplies e.routes (Receiver p))).hi + e.delta.hi ≤ (e.rims p).lo

end RainwaterCourt
