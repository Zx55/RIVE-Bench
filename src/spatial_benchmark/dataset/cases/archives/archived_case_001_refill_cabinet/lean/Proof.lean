import Spec

namespace RefillCabinet

open SpatialProofs

theorem optionAtTarget {world : World} {target : Bay} {mark : Mark}
    (only : ∀ bay, Qualifies world bay ↔ bay = target) :
    Option world mark ↔ Reaches world target mark := by
  cases target <;> simp [Option, only]

theorem targetFromReading {reading : Reading} {world : World} {target : Bay}
    (seen : Admits reading world)
    (join : ∀ bay, reading.blue bay = true ∧ reading.loop bay = true ↔ bay = target) :
    ∀ bay, Qualifies world bay ↔ bay = target := by
  intro bay
  have map := seen.1 bay
  simpa only [Qualifies, ← map.1, ← map.2.1] using join bay

theorem crossesFromBounds {reading : Reading} {world : World} {bay : Bay} {mark : Mark}
    (seen : Admits reading world)
    (left : (reading.leftEdge mark).hi ≤ (reading.lane bay).lo)
    (right : (reading.lane bay).hi ≤ (reading.rightEdge mark).lo) :
    Reaches world bay mark := by
  have x := (seen.1 bay).2.2
  have edges := seen.2 mark
  refine ⟨edges.2.2, ?_, ?_⟩
  · have lower := edges.1.2
    have lane := x.1
    omega
  · have upper := edges.2.1.1
    have lane := x.2
    omega

theorem missesToLeft {reading : Reading} {world : World} {bay : Bay} {mark : Mark}
    (seen : Admits reading world)
    (separation : (reading.rightEdge mark).hi < (reading.lane bay).lo) :
    ¬ Reaches world bay mark := by
  intro hit
  have before := strictlySeparated (seen.2 mark).2.1 (seen.1 bay).2.2 separation
  have within := hit.2.2
  omega

theorem missesToRight {reading : Reading} {world : World} {bay : Bay} {mark : Mark}
    (seen : Admits reading world)
    (separation : (reading.lane bay).hi < (reading.leftEdge mark).lo) :
    ¬ Reaches world bay mark := by
  intro hit
  have after := strictlySeparated (seen.1 bay).2.2 (seen.2 mark).1 separation
  have within := hit.2.1
  omega

end RefillCabinet
