import SpatialProofs

namespace ParkStaging

inductive Bay where
  | a | b | c | d
  deriving DecidableEq, Repr

structure Band where
  lo : Int
  hi : Int

abbrev Band.contains (band : Band) (n : Int) : Prop := band.lo ≤ n ∧ n ≤ band.hi

structure State where
  walkCrossings : List Int
  bankCrossings : List Int
  center : Bay → Int
  beamAboveTab : Bay → Int

abbrev odd (xs : List Int) : Bool := decide (xs.length % 2 = 1)

abbrev socketInside (world : State) : Bool := odd world.walkCrossings

abbrev bayInside (world : State) (bay : Bay) : Bool :=
  odd (world.bankCrossings.filter fun x => decide (x < world.center bay))

abbrev Qualifies (world : State) (bay : Bay) : Prop :=
  socketInside world = bayInside world bay ∧ 0 < world.beamAboveTab bay

abbrev choices : List Bay := [.a, .b, .c, .d]

abbrev selected (world : State) : List Bay := choices.filter fun bay => decide (Qualifies world bay)

structure Evidence where
  registeredCrossings : List Int
  firstCut : Band
  secondCut : Band
  bayCenters : Bay → Band
  clearance : Bay → Band

-- This contract starts after images establish complete coverage, proper crossings,
-- and the shared physical identity of the one repeated encounter.
structure Compatible (source : Evidence) (world : State) : Prop where
  walkway : world.walkCrossings.Perm source.registeredCrossings
  bank : ∃ near far, world.bankCrossings = [near, far] ∧
    source.firstCut.contains near ∧ source.secondCut.contains far
  centers : ∀ bay, (source.bayCenters bay).contains (world.center bay)
  beam : ∀ bay, (source.clearance bay).contains (world.beamAboveTab bay)

abbrev InBank (e : Evidence) (bay : Bay) : Prop :=
  e.firstCut.hi < (e.bayCenters bay).lo ∧ (e.bayCenters bay).hi < e.secondCut.lo

abbrev PastBank (e : Evidence) (bay : Bay) : Prop :=
  e.firstCut.hi < (e.bayCenters bay).lo ∧ e.secondCut.hi < (e.bayCenters bay).lo

end ParkStaging
