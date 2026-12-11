import SpatialProofs

namespace GreenhouseLip

inductive Tray | a | b | c | d

structure State where
  lipA : Int
  lipB : Int
  lipC : Int
  lipD : Int
  openA : Int
  openB : Int
  openC : Int
  openD : Int

-- Only open inlets can feed a tray. A lower open lip overflows first.
def passes (s : State) : Tray → Prop
  | .a => s.openA = 1 ∧ (s.openB = 0 ∨ s.lipA < s.lipB) ∧ (s.openC = 0 ∨ s.lipA < s.lipC) ∧ (s.openD = 0 ∨ s.lipA < s.lipD)
  | .b => s.openB = 1 ∧ (s.openA = 0 ∨ s.lipB < s.lipA) ∧ (s.openC = 0 ∨ s.lipB < s.lipC) ∧ (s.openD = 0 ∨ s.lipB < s.lipD)
  | .c => s.openC = 1 ∧ (s.openA = 0 ∨ s.lipC < s.lipA) ∧ (s.openB = 0 ∨ s.lipC < s.lipB) ∧ (s.openD = 0 ∨ s.lipC < s.lipD)
  | .d => s.openD = 1 ∧ (s.openA = 0 ∨ s.lipD < s.lipA) ∧ (s.openB = 0 ∨ s.lipD < s.lipB) ∧ (s.openC = 0 ∨ s.lipD < s.lipC)


instance (s : State) (t : Tray) : Decidable (passes s t) := by
  cases t <;> simp only [passes] <;> infer_instance

end GreenhouseLip
