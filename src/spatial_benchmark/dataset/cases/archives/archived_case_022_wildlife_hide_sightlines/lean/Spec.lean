import SpatialProofs

namespace WildlifeHide

structure Point where
  x : Int
  y : Int
  z : Int

structure Face where
  y : Int
  left : Int
  right : Int
  sill : Int
  top : Int

structure Bound where
  lo : Int
  hi : Int

def depth (s t : Point) : Int := t.y - s.y

def xAt (s t : Point) (m : Face) : Int :=
  s.x * depth s t + (t.x - s.x) * (m.y - s.y)

def zAt (s t : Point) (m : Face) : Int :=
  s.z * depth s t + (t.z - s.z) * (m.y - s.y)

def faceMargin (s t : Point) (m : Face) (edge : Nat) : Int :=
  if edge = 0 then xAt s t m - m.left * depth s t
  else if edge = 1 then m.right * depth s t - xAt s t m
  else if edge = 2 then zAt s t m - m.sill * depth s t
  else m.top * depth s t - zAt s t m

def margins (s t : Point) (mouths : Fin 4 → Face) (i : Fin 16) : Int :=
  let face : Fin 4 := ⟨i.val / 4, by have _ := i.isLt; omega⟩
  faceMargin s t (mouths face) (i.val % 4)

def Clears (values : Fin 16 → Int) : Prop := ∀ i, 0 < values i

instance (v : Fin 16 → Int) : Decidable (Clears v) := inferInstanceAs (Decidable (∀ i : Fin 16, 0 < v i))

def Bounded (seen : Fin 16 → Bound) (values : Fin 16 → Int) (d : Int) : Prop :=
  ∀ i, (seen i).lo * d ≤ values i ∧ values i ≤ (seen i).hi * d

instance (seen : Fin 16 → Bound) (v : Fin 16 → Int) (d : Int) : Decidable (Bounded seen v d) :=
  inferInstanceAs (Decidable (∀ i : Fin 16, (seen i).lo * d ≤ v i ∧ v i ≤ (seen i).hi * d))

end WildlifeHide
