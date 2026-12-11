import Spec

namespace InspectionFlap

theorem whollyBelow {inner outer : Rect}
    (left : outer.left ≤ inner.left) (right : inner.right ≤ outer.right)
    (bottom : outer.bottom ≤ inner.bottom) (top : inner.top ≤ outer.top) :
    WholeUnder inner outer := ⟨left, right, bottom, top⟩

end InspectionFlap
