import Spec

namespace InspectionRack

theorem noWallBetweenFaces {window real beam : Span} {t x : Int}
    (read : compatible window real t) (dx : lies beam x)
    (openEvery : inOpening t beam window = true) : real.lo < x ∧ x < real.hi := by
  simp [inOpening] at openEvery
  unfold compatible at read
  unfold lies at dx
  omega

theorem opaqueForEveryRay {window real beam : Span} {t x : Int}
    (read : compatible window real t) (dx : lies beam x)
    (blocked : apart t beam window = true) : x < real.lo ∨ real.hi < x := by
  simp [apart] at blocked
  unfold compatible at read
  unfold lies at dx
  omega

theorem bothOriginalEdges {o : RailOrder}
    (near : nearRed o = true) (far : farBlue o = true) : o = .rbg := by
  cases o <;> simp_all [nearRed,farBlue]

theorem bothTwinEdges {o : RailOrder}
    (near : nearRed o = false) (far : farBlue o = true) : o = .brg ∨ o = .bgr := by
  cases o <;> simp_all [nearRed,farBlue]

theorem onlyFarEdge {o : RailOrder} (far : farBlue o = true) :
    o = .rbg ∨ o = .brg ∨ o = .bgr := by
  cases o <;> simp_all [farBlue]

theorem onlyNearEdge {o : RailOrder} (near : nearRed o = true) :
    o = .rbg ∨ o = .rgb ∨ o = .grb := by
  cases o <;> simp_all [nearRed]

end InspectionRack
