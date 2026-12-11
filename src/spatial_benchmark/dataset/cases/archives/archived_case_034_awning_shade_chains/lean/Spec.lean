import SpatialProofs

namespace AwningChains

inductive Roller | striped | plain deriving DecidableEq
inductive Sleeve | paired | wide deriving DecidableEq
inductive Tangent | left | right deriving DecidableEq

def signed : Tangent → Int
  | .left => -1
  | .right => 1

structure Rig where
  driven : Roller
  pull : Tangent
  stripeSleeve : Sleeve
  plainSleeve : Sleeve
  stripeWrap : Tangent
  plainWrap : Tangent

def Rig.sleeve (w : Rig) : Roller → Sleeve
  | .striped => w.stripeSleeve
  | .plain => w.plainSleeve

def Rig.wrap (w : Rig) : Roller → Tangent
  | .striped => w.stripeWrap
  | .plain => w.plainWrap

-- Setting the chain's vertical derivative to -1 fixes the rotation sign.
-- The two positive radii only change the absolute speed.
def vertical (pull wrap : Tangent) : Int := -signed pull * signed wrap

def EdgeMotion (w : Rig) (i : Fin 4) : Prop :=
  match i with
  | 0 => w.driven = .striped ∧ vertical w.pull (w.wrap w.driven) = 1
  | 1 => w.driven = .plain ∧ vertical w.pull (w.wrap w.driven) = -1
  | 2 => w.driven = .striped ∧ vertical w.pull (w.wrap w.driven) = -1
  | 3 => w.driven = .plain ∧ vertical w.pull (w.wrap w.driven) = 1

structure Sight where
  gripSleeve : Sleeve
  stripeSleeve : Sleeve
  plainSleeve : Sleeve
  pull : Tangent
  stripeWrap : Tangent
  plainWrap : Tangent

def Seen (read : Sight) (w : Rig) : Prop :=
  w.sleeve w.driven = read.gripSleeve ∧
  w.stripeSleeve = read.stripeSleeve ∧
  w.plainSleeve = read.plainSleeve ∧
  w.pull = read.pull ∧
  w.stripeWrap = read.stripeWrap ∧
  w.plainWrap = read.plainWrap

def mainSight : Sight := ⟨.paired,.paired,.wide,.left,.right,.left⟩
def otherSight : Sight := ⟨.wide,.paired,.wide,.left,.right,.left⟩

end AwningChains
