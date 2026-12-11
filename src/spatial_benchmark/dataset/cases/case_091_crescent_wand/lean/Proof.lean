import Spec

namespace CrescentWand

theorem quarterGuide {e : Evidence} {w : World} (h : Admits e w) :
    w.short = false := h.2.2.1

end CrescentWand
