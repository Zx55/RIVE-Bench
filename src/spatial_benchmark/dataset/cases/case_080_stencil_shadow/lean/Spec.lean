import SpatialProofs

namespace StencilShadow

structure Tile where
  x : Int
  y : Int
  half : Int

structure Samples where
  green : Tile
  ochre : Tile
  rust : Tile
  plum : Tile

def Samples.at (s : Samples) : Fin 4 → Tile
  | 0 => s.green
  | 1 => s.ochre
  | 2 => s.rust
  | 3 => s.plum

structure Optics where
  oldCenter : Int
  oldRadius : Int
  rimMicrons : Int
  socketShift : Int
  samples : Samples

def transfer (w : Optics) : Int :=
  ((1000*w.oldRadius-w.rimMicrons)*w.socketShift)/w.rimMicrons

def shadowX (w : Optics) : Int := w.oldCenter - transfer w

def gap (a b : Int) : Int := max (a-b) (b-a)

def farX (x : Int) (s : Tile) : Int := gap x s.x + s.half
def farY (s : Tile) : Int := gap 0 s.y + s.half
def squared (x : Int) : Int := x*x

def covered (x radius : Int) (s : Tile) : Prop :=
  squared (farX x s) + squared (farY s) ≤ squared radius

def Covered (w : Optics) (i : Fin 4) : Prop := covered (shadowX w) w.oldRadius (w.samples.at i)

def band (n lo hi : Int) : Prop := lo ≤ n ∧ n ≤ hi

def shape (s : Tile) (x y : Int) : Prop :=
  band s.x (x-4) (x+4) ∧ band s.y (y-4) (y+4) ∧ band s.half 70 74

def Seen (high : Bool) (w : Optics) : Prop :=
  (if high then band w.oldCenter 246 254 ∧ band w.oldRadius 267 273
   else band w.oldCenter 121 129 ∧ band w.oldRadius 222 228) ∧
  band w.rimMicrons 178000 182000 ∧ band w.socketShift 1434 1446 ∧
  shape w.samples.green (-443) (-60) ∧ shape w.samples.ochre (-197) 0 ∧
  shape w.samples.rust (-737) (-33) ∧ shape w.samples.plum (-470) 235

end StencilShadow
