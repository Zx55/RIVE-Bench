import Spec

namespace Greenhouse

def advances (graph : List (Node × Node)) : Node → List Node → Bool
  | _, [] => true
  | here, next :: rest =>
      decide ((here, next) ∈ graph ∨ (next, here) ∈ graph) && advances graph next rest

def destination : Node → List Node → Node
  | here, [] => here
  | _, next :: rest => destination next rest

theorem walk_reaches (graph : List (Node × Node)) (here : Node) (steps : List Node)
    (reach : Reachable graph here) (walk : advances graph here steps = true) :
    Reachable graph (destination here steps) := by
  induction steps generalizing here with
  | nil => exact reach
  | cons next rest ih =>
      simp only [advances, Bool.and_eq_true, decide_eq_true_eq] at walk
      rcases walk.1 with via | via
      · exact ih next (Reachable.forward reach via) walk.2
      · exact ih next (Reachable.backward reach via) walk.2

theorem route (world : World) (steps : List Node)
    (walk : advances (edges world) .inlet steps = true) :
    option world (destination .inlet steps) :=
  walk_reaches _ _ _ Reachable.inlet walk

def closed (graph : List (Node × Node)) (cut : List Node) : Bool :=
  graph.all (fun (a, b) => (cut.contains a) == (cut.contains b))

theorem inside_cut {graph : List (Node × Node)} {cut : List Node}
    (all : closed graph cut = true) (start : cut.contains Node.inlet = true)
    {node : Node} (reach : Reachable graph node) : cut.contains node = true := by
  unfold closed at all
  induction reach with
  | inlet => exact start
  | @forward a b _ edge ih =>
      have matchEdge := List.all_eq_true.mp all (a, b) edge
      exact (eq_of_beq matchEdge).symm.trans ih
  | @backward a b _ edge ih =>
      have matchEdge := List.all_eq_true.mp all (b, a) edge
      exact (eq_of_beq matchEdge).trans ih

theorem blocked (world : World) (cut : List Node) (outlet : Node)
    (closure : closed (edges world) cut = true)
    (start : cut.contains Node.inlet = true) (outside : cut.contains outlet = false) :
    ¬ option world outlet := by
  intro reaches
  have included := inside_cut closure start reaches
  rw [outside] at included
  contradiction

theorem unique (world clues : World) (known : Conforms world clues) : world = clues := by
  cases world
  cases clues
  simp_all [Conforms]

theorem transfer_option (clues : World) (outlet : Node) (world : World)
    (known : Conforms world clues) : option world outlet ↔ option clues outlet := by
  rw [unique world clues known]

end Greenhouse
