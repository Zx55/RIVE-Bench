import SpatialProofs

open SpatialProofs

namespace WorkbenchFit

abbrev World := Size × Size

def admissible (box bay : SizeBounds) (world : World) : Prop :=
  box.Contains world.1 ∧ bay.Contains world.2

def binFits (world : World) : Prop := Fits world.1 world.2

def shortDepth (world : World) : Prop :=
  world.1.width < world.2.width ∧ world.1.height < world.2.height ∧
    world.2.depth ≤ world.1.depth

def narrowOpening (world : World) : Prop := world.2.width ≤ world.1.width

def lowOpening (world : World) : Prop := world.2.height ≤ world.1.height

def sameSideProfile (a b : Size) : Prop := a.depth = b.depth ∧ a.height = b.height

end WorkbenchFit
