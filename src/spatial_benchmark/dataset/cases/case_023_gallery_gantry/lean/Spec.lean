import SpatialProofs

namespace GalleryRail

structure Stop where
  diamond : Int
  round : Int
  deriving DecidableEq

inductive Rail where
  | diamond | round
  deriving DecidableEq

def datum (s : Stop) : Rail → Int
  | .diamond => s.diamond
  | .round => s.round

structure World where
  first : Stop
  second : Stop
  third : Stop
  owner : Rail
  offset : Int
  lead : Int

def head (w : World) (s : Stop) : Int := datum s w.owner + w.offset

inductive Choice where
  | a | b | c | d
  deriving DecidableEq, BEq

def sq (v : Int) : Int := v * v

def Reach (headX socketX socketY length : Int) : Prop :=
  sq (headX - socketX) + sq socketY ≤ sq length

instance (a b c d : Int) : Decidable (Reach a b c d) := by
  unfold Reach
  infer_instance

def option (socket : Choice → Int × Int) (w : World) (choice : Choice) : Prop :=
  Reach (head w w.third) (socket choice).1 (socket choice).2 w.lead

instance (socket : Choice → Int × Int) (w : World) (choice : Choice) : Decidable (option socket w choice) := by
  unfold option
  infer_instance

def answers (socket : Choice → Int × Int) (w : World) : List Choice :=
  [.a, .b, .c, .d].filter fun choice => decide (option socket w choice)

structure Band where
  lo : Int
  hi : Int

abbrev Band.Has (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi


structure Evidence where
  diamondFirst : Band
  diamondSecond : Band
  roundFirst : Band
  roundSecond : Band
  diamondThird : Band
  roundThird : Band
  cable : Band
  socketX : Choice → Band
  socketDepth : Choice → Band

structure Compatible (seen : Evidence) (fixtures : Choice → Int × Int) (world : World) : Prop where
  first : (if world.owner = .diamond then seen.diamondFirst else seen.roundFirst).Has world.offset
  second : (if world.owner = .diamond then seen.diamondSecond else seen.roundSecond).Has world.offset
  diamond : seen.diamondThird.Has world.third.diamond
  round : seen.roundThird.Has world.third.round
  cable : seen.cable.Has world.lead
  socketX : ∀ choice, (seen.socketX choice).Has (fixtures choice).1
  socketDepth : ∀ choice, (seen.socketDepth choice).Has (fixtures choice).2

end GalleryRail
