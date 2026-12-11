import SpatialProofs
import Std

namespace DripPlate

structure Band where
  lo : Int
  hi : Int

def bounded (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

structure Grade where
  east : Bool
  front : Bool
  width : Int
  depth : Int
  xRise : Int
  yRise : Int

structure Opening where
  east : Bool
  front : Bool
  xLo : Int
  xHi : Int
  yLo : Int
  yHi : Int

structure World where
  grade : Grade
  mouths : Fin 4 → Opening

structure SourceGrade where
  east : Bool
  front : Bool
  width : Band
  depth : Band
  xRise : Band
  yRise : Band

structure SourceMouth where
  east : Bool
  front : Bool
  xLo : Band
  xHi : Band
  yLo : Band
  yHi : Band

structure Evidence where
  grade : SourceGrade
  mouths : Fin 4 → SourceMouth

-- Width and depth denote half-extents. The downhill gradient has positive
-- component magnitudes xRise and yRise, with its signs stored separately.
-- Width * yRise / xRise is its depth coordinate when it meets a width edge.
-- Intersections are strict to keep the outlet away from mouths and corners.
def Catches (g : Grade) (m : Opening) : Prop :=
  g.east = m.east ∧ g.front = m.front ∧
  0 < g.xRise ∧ 0 < g.yRise ∧
  g.width * g.yRise < g.depth * g.xRise ∧
  m.xLo < g.width ∧ g.width < m.xHi ∧
  m.yLo * g.xRise < g.width * g.yRise ∧
  g.width * g.yRise < m.yHi * g.xRise

def answer (w : World) (i : Fin 4) : Prop := Catches w.grade (w.mouths i)

def registerGrade (e : SourceGrade) (g : Grade) : Prop :=
  e.east = g.east ∧ e.front = g.front ∧
  bounded e.width g.width ∧ bounded e.depth g.depth ∧
  bounded e.xRise g.xRise ∧ bounded e.yRise g.yRise

def registerMouth (e : SourceMouth) (m : Opening) : Prop :=
  e.east = m.east ∧ e.front = m.front ∧
  bounded e.xLo m.xLo ∧ bounded e.xHi m.xHi ∧
  bounded e.yLo m.yLo ∧ bounded e.yHi m.yHi

def Admits (e : Evidence) (w : World) : Prop :=
  registerGrade e.grade w.grade ∧ ∀ i, registerMouth (e.mouths i) (w.mouths i)

def StableLanding (g : SourceGrade) (m : SourceMouth) : Prop :=
  g.east = m.east ∧ g.front = m.front ∧
  0 < g.xRise.lo ∧ 0 < g.yRise.lo ∧
  0 ≤ g.width.lo ∧ 0 ≤ g.depth.lo ∧ 0 ≤ m.yLo.lo ∧ 0 ≤ m.yHi.lo ∧
  g.width.hi * g.yRise.hi < g.depth.lo * g.xRise.lo ∧
  m.xLo.hi < g.width.lo ∧ g.width.hi < m.xHi.lo ∧
  m.yLo.hi * g.xRise.hi < g.width.lo * g.yRise.lo ∧
  g.width.hi * g.yRise.hi < m.yHi.lo * g.xRise.lo

def OtherQuadrant (g : SourceGrade) (m : SourceMouth) : Prop :=
  g.east ≠ m.east ∨ g.front ≠ m.front

instance (b : Band) (x : Int) : Decidable (bounded b x) :=
  inferInstanceAs (Decidable (_ ≤ _ ∧ _ ≤ _))
instance (g : Grade) (m : Opening) : Decidable (Catches g m) :=
  inferInstanceAs (Decidable (g.east = m.east ∧ g.front = m.front ∧
    0 < g.xRise ∧ 0 < g.yRise ∧
    g.width * g.yRise < g.depth * g.xRise ∧
    m.xLo < g.width ∧ g.width < m.xHi ∧
    m.yLo * g.xRise < g.width * g.yRise ∧
    g.width * g.yRise < m.yHi * g.xRise))
instance (w : World) (i : Fin 4) : Decidable (answer w i) :=
  inferInstanceAs (Decidable (Catches w.grade (w.mouths i)))
instance (e : SourceGrade) (g : Grade) : Decidable (registerGrade e g) :=
  inferInstanceAs (Decidable (e.east = g.east ∧ e.front = g.front ∧
    bounded e.width g.width ∧ bounded e.depth g.depth ∧ bounded e.xRise g.xRise ∧ bounded e.yRise g.yRise))
instance (e : SourceMouth) (m : Opening) : Decidable (registerMouth e m) :=
  inferInstanceAs (Decidable (e.east = m.east ∧ e.front = m.front ∧
    bounded e.xLo m.xLo ∧ bounded e.xHi m.xHi ∧ bounded e.yLo m.yLo ∧ bounded e.yHi m.yHi))
instance (e : Evidence) (w : World) : Decidable (Admits e w) :=
  inferInstanceAs (Decidable (registerGrade e.grade w.grade ∧ ∀ (i : Fin 4), registerMouth (e.mouths i) (w.mouths i)))
instance (g : SourceGrade) (m : SourceMouth) : Decidable (StableLanding g m) :=
  inferInstanceAs (Decidable (g.east = m.east ∧ g.front = m.front ∧
    0 < g.xRise.lo ∧ 0 < g.yRise.lo ∧
    0 ≤ g.width.lo ∧ 0 ≤ g.depth.lo ∧ 0 ≤ m.yLo.lo ∧ 0 ≤ m.yHi.lo ∧
    g.width.hi * g.yRise.hi < g.depth.lo * g.xRise.lo ∧
    m.xLo.hi < g.width.lo ∧ g.width.hi < m.xHi.lo ∧
    m.yLo.hi * g.xRise.hi < g.width.lo * g.yRise.lo ∧
    g.width.hi * g.yRise.hi < m.yHi.lo * g.xRise.lo))
instance (g : SourceGrade) (m : SourceMouth) : Decidable (OtherQuadrant g m) :=
  inferInstanceAs (Decidable (g.east ≠ m.east ∨ g.front ≠ m.front))

end DripPlate
