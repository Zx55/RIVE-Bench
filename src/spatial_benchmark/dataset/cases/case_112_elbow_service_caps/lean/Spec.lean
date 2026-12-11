import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def nearFits (s : List Int) (y : Int) : Bool :=
  decide (3 * s[0]! < y ∧ y < 3 * s[1]!)

def farFits (s : List Int) (y : Int) : Bool :=
  decide (3 * s[2]! < 2 * y ∧ 2 * y < 3 * s[3]!)

def caps (s : List Int) : List Int := [s[4]!, s[5]!, s[6]!, s[7]!]

def nearVerdicts (s : List Int) : List Int :=
  (caps s).map fun y => if nearFits s y then 1 else 0

def farVerdicts (s : List Int) : List Int :=
  (caps s).map fun y => if farFits s y then 1 else 0

def verdicts (s : List Int) : List Int :=
  (caps s).map fun y => if nearFits s y && farFits s y then 1 else 0

end Survey
