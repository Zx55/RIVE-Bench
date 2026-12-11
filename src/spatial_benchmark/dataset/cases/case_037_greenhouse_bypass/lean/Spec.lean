import SpatialProofs

namespace Greenhouse

inductive Node where
  | inlet | tee | header | basil | transfer | chives | sage | mint
  deriving DecidableEq, Repr

structure World where
  serviceOnBypass : Bool
  c1Joins : Bool
  c2Joins : Bool
  c3Joins : Bool
  c4Joins : Bool
  deriving DecidableEq, Repr

inductive Cue where
  | tag | c1 | c2 | c3 | c4
  deriving DecidableEq

def cues : List Cue := [.tag, .c1, .c2, .c3, .c4]

def readCue (world : World) : Cue → Bool
  | .tag => world.serviceOnBypass
  | .c1 => world.c1Joins
  | .c2 => world.c2Joins
  | .c3 => world.c3Joins
  | .c4 => world.c4Joins

/-- These are the placed tube registrations after contracting unbranched spans and caps. -/
def edges (world : World) : List (Node × Node) :=
  let fixed := [(Node.inlet, Node.tee), (Node.header, Node.mint)]
  let keptSpool := if world.serviceOnBypass then (Node.tee, Node.header) else (.tee, .basil)
  let junctions := [
    (world.c1Joins, (Node.header, Node.transfer)),
    (world.c2Joins, (Node.header, Node.basil)),
    (world.c3Joins, (Node.transfer, Node.chives)),
    (world.c4Joins, (Node.chives, Node.sage))]
  fixed ++ [keptSpool] ++ (junctions.filter Prod.fst).map Prod.snd

inductive Reachable (graph : List (Node × Node)) : Node → Prop where
  | inlet : Reachable graph .inlet
  | forward : Reachable graph a → (a, b) ∈ graph → Reachable graph b
  | backward : Reachable graph a → (b, a) ∈ graph → Reachable graph b

def option (world : World) (outlet : Node) : Prop := Reachable (edges world) outlet

def Conforms (world clues : World) : Prop :=
  world.serviceOnBypass = clues.serviceOnBypass ∧
  world.c1Joins = clues.c1Joins ∧ world.c2Joins = clues.c2Joins ∧
  world.c3Joins = clues.c3Joins ∧ world.c4Joins = clues.c4Joins

def agreesExcept (omitted : Cue) (base alt : World) : Bool :=
  cues.all (fun cue => cue == omitted || readCue base cue == readCue alt cue)

/-- Center heights and tube radius are in millimetres. A true cross has a shared bore. -/
structure CrossingShape where
  lowerAxis : Int
  lateralAxis : Int
  radius : Int
  sharedBore : Bool

def Supports (shape : CrossingShape) (joins : Bool) : Prop :=
  0 < shape.radius ∧ (
    if joins then shape.sharedBore = true ∧ shape.lowerAxis = shape.lateralAxis
    else shape.sharedBore = false ∧ shape.lowerAxis + shape.radius < shape.lateralAxis - shape.radius
  )

end Greenhouse
