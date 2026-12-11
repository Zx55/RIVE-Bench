import Spec

namespace IndexedShuttle

theorem startingSide {e : Evidence} {w : World} (h : Admits e w) :
    e.loadCCW = w.loadCCW := h.2.2.2.2.2.1

theorem destinationSide {e : Evidence} {w : World} (h : Admits e w) :
    e.outputCCW = w.outputCCW := h.2.2.2.2.2.2.1

end IndexedShuttle
