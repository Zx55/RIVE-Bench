import Spec

namespace MarketChain

theorem observedPath (e : Evidence) (w : World) (t : Mark) (h : Admits e w) :
    afterRemoval w t ↔ supported e t := by
  unfold afterRemoval supported
  rw [h.1, h.2.1, h.2.2]

end MarketChain
