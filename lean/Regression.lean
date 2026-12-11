import SpatialProofs

open SpatialProofs

/-- Synthetic intervals exercise the workbench lemmas. They are not image measures. -/
example (box bay : Size)
    (boxSeen : SizeBounds.Contains ⟨⟨470, 490⟩, ⟨670, 690⟩, ⟨420, 450⟩⟩ box)
    (baySeen : SizeBounds.Contains ⟨⟨1000, 1080⟩, ⟨880, 920⟩, ⟨630, 680⟩⟩ bay) :
    Fits box bay :=
  fitFromBounds boxSeen baySeen (by decide) (by decide) (by decide)

example (box bay : Size)
    (boxSeen : SizeBounds.Contains ⟨⟨470, 490⟩, ⟨670, 690⟩, ⟨420, 450⟩⟩ box)
    (baySeen : SizeBounds.Contains ⟨⟨1000, 1080⟩, ⟨500, 550⟩, ⟨630, 680⟩⟩ bay) :
    ¬ Fits box bay :=
  blockedDepthFromBounds boxSeen baySeen (by decide)

example :
    let a : Size := ⟨480, 680, 430⟩
    let b : Size := ⟨1040, 690, 650⟩
    let c : Size := ⟨1040, 670, 650⟩
    (⟨660, 700⟩ : Interval).Contains b.depth ∧
    (⟨660, 700⟩ : Interval).Contains c.depth ∧ Fits a b ∧ ¬ Fits a c := by
  unfold Interval.Contains
  decide
