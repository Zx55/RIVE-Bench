import Spec

namespace GuideTray

theorem knotInside {w : World} {k : Option}
    (h : KnotCovered (patch w k) w.window) : outcome w k := h

end GuideTray
