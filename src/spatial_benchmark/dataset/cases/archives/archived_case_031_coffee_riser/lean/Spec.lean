import SpatialProofs

namespace CoffeeRiser

structure Rect where
  left : Int
  right : Int
  bottom : Int
  top : Int

structure Cap where
  x : Int
  y : Int
  radius : Int

def Cap.extents (c : Cap) : Rect :=
  ⟨c.x-c.radius, c.x+c.radius, c.y-c.radius, c.y+c.radius⟩

structure Caps where
  ochre : Cap
  blue : Cap
  plum : Cap
  green : Cap

def Caps.at (caps : Caps) : Fin 4 → Cap
  | 0 => caps.ochre
  | 1 => caps.blue
  | 2 => caps.plum
  | 3 => caps.green

def Rect.flip (o : Rect) : Rect := ⟨-o.right,-o.left,-o.top,-o.bottom⟩

structure World where
  turned : Bool
  plate : Rect
  caps : Caps

def restored (w : World) : Rect := if w.turned then w.plate.flip else w.plate

def enclosed (a b : Rect) : Prop :=
  b.left ≤ a.left ∧ a.right ≤ b.right ∧ b.bottom ≤ a.bottom ∧ a.top ≤ b.top

-- The coordinate extrema of a full circular cap are its center plus or minus its radius.
def CapFits (w : World) (i : Fin 4) : Prop := enclosed (w.caps.at i).extents (restored w)

def near (a b : Int) : Prop := b-12 ≤ a ∧ a ≤ b+12

def reading (a b : Rect) : Prop :=
  near a.left b.left ∧ near a.right b.right ∧ near a.bottom b.bottom ∧ near a.top b.top

def panelReading : Rect := ⟨100,400,-80,188⟩

def capReadings : Caps := ⟨⟨365,61,73⟩,⟨-225,-64,50⟩,⟨-300,149,56⟩,⟨225,64,50⟩⟩

def insetMark (w : World) : Int := if w.turned then -335 else 335

def Seen (insetX : Int) (w : World) : Prop :=
  near (insetMark w) insetX ∧ reading w.plate panelReading ∧
  reading w.caps.ochre.extents capReadings.ochre.extents ∧
  reading w.caps.blue.extents capReadings.blue.extents ∧
  reading w.caps.plum.extents capReadings.plum.extents ∧
  reading w.caps.green.extents capReadings.green.extents

-- Matching the rectangular outer patch permits a half-turn, but no quarter-turn.
def widthOf (quarterTurns : Fin 4) : Nat :=
  if quarterTurns.val % 2 = 0 then 1180 else 640

end CoffeeRiser
