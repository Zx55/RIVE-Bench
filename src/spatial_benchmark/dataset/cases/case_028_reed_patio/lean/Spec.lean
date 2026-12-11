import SpatialProofs

namespace ReedPatio

structure Band where
  lo : Int
  hi : Int

structure World where
  pot : Int
  paver : Fin 4 → Int

structure Observation where
  view1 : Band
  view2 : Band
  paver : Fin 4 → Band

def lower (obs : Observation) : Int := max obs.view1.lo obs.view2.lo

def upper (obs : Observation) : Int := min obs.view1.hi obs.view2.hi

abbrev FitsAt (obs : Observation) (scale : Int) (world : World) : Prop :=
  (scale * obs.view1.lo ≤ world.pot ∧ world.pot ≤ scale * obs.view1.hi) ∧
  (scale * obs.view2.lo ≤ world.pot ∧ world.pot ≤ scale * obs.view2.hi) ∧
  (∀ k, scale * (obs.paver k).lo ≤ world.paver k ∧ world.paver k ≤ scale * (obs.paver k).hi)

def distanceNumerator (world : World) (pick : Fin 4) : Int :=
  (world.paver pick - world.pot) * (world.paver pick - world.pot)

abbrev nearest (world : World) (pick : Fin 4) : Prop :=
  ∀ other, pick ≠ other → distanceNumerator world pick < distanceNumerator world other

abbrev SufficientPair (obs : Observation) (pick other : Fin 4) : Prop :=
  ((obs.paver pick).hi < (obs.paver other).lo ∧
    2 * upper obs < (obs.paver pick).lo + (obs.paver other).lo) ∨
  ((obs.paver other).hi < (obs.paver pick).lo ∧
    (obs.paver pick).hi + (obs.paver other).hi < 2 * lower obs)

end ReedPatio
