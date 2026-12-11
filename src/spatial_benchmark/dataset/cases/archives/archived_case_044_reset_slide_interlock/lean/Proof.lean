import Spec

namespace ResetSlide

theorem extractsOfBothClawsClear {w : World} {o : Option}
    (left : Clear (offset w (cover w o).left))
    (right : Clear (offset w (cover w o).right)) : outcome w o := ⟨left, right⟩

end ResetSlide
