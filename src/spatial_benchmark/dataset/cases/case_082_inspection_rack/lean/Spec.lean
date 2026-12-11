import SpatialProofs

namespace InspectionRack

inductive Screen | red | blue | green deriving DecidableEq

inductive RailOrder | rbg | rgb | brg | bgr | grb | gbr deriving DecidableEq

def nearRed : RailOrder → Bool
  | .rbg | .rgb | .grb => true
  | _ => false

def farBlue : RailOrder → Bool
  | .rbg | .brg | .bgr => true
  | _ => false

def retained : RailOrder → Screen × Screen
  | .rbg => (.blue,.green)
  | .rgb => (.green,.blue)
  | .brg => (.red,.green)
  | .bgr => (.green,.red)
  | .grb => (.red,.blue)
  | .gbr => (.blue,.red)

structure Span where
  lo : Int
  hi : Int

structure WindowSet where
  red : List Span
  blue : List Span
  green : List Span

def WindowSet.of (windows : WindowSet) : Screen → List Span
  | .red => windows.red
  | .blue => windows.blue
  | .green => windows.green

structure PerDot where
  near : Span
  far : Span
  nearFace : Span
  farFace : Span

structure ViewBundle where
  yellow : PerDot
  purple : PerDot
  red : PerDot
  blue : PerDot

def ViewBundle.of (rays : ViewBundle) : Fin 4 → PerDot
  | 0 => rays.yellow
  | 1 => rays.purple
  | 2 => rays.red
  | 3 => rays.blue

def inOpening (tol : Int) (ray window : Span) : Bool :=
  decide (window.lo + tol < ray.lo ∧ ray.hi < window.hi - tol)

def apart (tol : Int) (ray window : Span) : Bool :=
  decide (ray.hi < window.lo - tol ∨ window.hi + tol < ray.lo)

def pathClear (windows : WindowSet) (rays : ViewBundle) (tol : Int) (o : RailOrder) (i : Fin 4) : Bool :=
  let path := rays.of i
  let sheets := retained o
  (windows.of sheets.1).any (inOpening tol path.near) &&
  (windows.of sheets.2).any (inOpening tol path.far)

def wholeBlocked (windows : WindowSet) (rays : ViewBundle) (tol : Int) (o : RailOrder) (i : Fin 4) : Bool :=
  let path := rays.of i
  let sheets := retained o
  (windows.of sheets.1).all (apart tol path.nearFace) ||
  (windows.of sheets.2).all (apart tol path.farFace)

def lies (span : Span) (x : Int) : Prop := span.lo ≤ x ∧ x ≤ span.hi

def compatible (nominal actual : Span) (error : Int) : Prop :=
  nominal.lo-error ≤ actual.lo ∧ actual.lo ≤ nominal.lo+error ∧
  nominal.hi-error ≤ actual.hi ∧ actual.hi ≤ nominal.hi+error

end InspectionRack
