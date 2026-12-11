import SpatialProofs

namespace ReversibleScreen

inductive Station where
  | a | b | c | d
deriving DecidableEq

structure State where
  stripLo : Int
  stripHi : Int
  nloA : Int
  nhiA : Int
  lloA : Int
  lhiA : Int
  rloA : Int
  rhiA : Int
  nloB : Int
  nhiB : Int
  lloB : Int
  lhiB : Int
  rloB : Int
  rhiB : Int
  nloC : Int
  nhiC : Int
  lloC : Int
  lhiC : Int
  rloC : Int
  rhiC : Int
  nloD : Int
  nhiD : Int
  lloD : Int
  lhiD : Int
  rloD : Int
  rhiD : Int

-- Each opaque prism projects a closed interval between its two extreme rays.
-- Cover the marked strip with one interval or a connected union of two or three.
def passes (s : State) (option : Station) : Prop :=
  let (nl, nh, ll, lh, rl, rh) := match option with
    | .a => (s.nloA, s.nhiA, s.lloA, s.lhiA, s.rloA, s.rhiA)
    | .b => (s.nloB, s.nhiB, s.lloB, s.lhiB, s.rloB, s.rhiB)
    | .c => (s.nloC, s.nhiC, s.lloC, s.lhiC, s.rloC, s.rhiC)
    | .d => (s.nloD, s.nhiD, s.lloD, s.lhiD, s.rloD, s.rhiD)
  let covers (a b : Int) := a ≤ s.stripLo ∧ s.stripHi ≤ b
  let joins (a b c d : Int) := a ≤ d ∧ c ≤ b
  let pair (a b c d : Int) :=
    joins a b c d ∧ (a ≤ s.stripLo ∨ c ≤ s.stripLo) ∧
      (s.stripHi ≤ b ∨ s.stripHi ≤ d)
  covers nl nh ∨ covers ll lh ∨ covers rl rh ∨
    pair nl nh ll lh ∨ pair nl nh rl rh ∨ pair ll lh rl rh ∨
    ((joins nl nh ll lh ∧ joins nl nh rl rh ∨
      joins nl nh ll lh ∧ joins ll lh rl rh ∨
      joins nl nh rl rh ∧ joins ll lh rl rh) ∧
     (nl ≤ s.stripLo ∨ ll ≤ s.stripLo ∨ rl ≤ s.stripLo) ∧
     (s.stripHi ≤ nh ∨ s.stripHi ≤ lh ∨ s.stripHi ≤ rh))

instance (s : State) (station : Station) : Decidable (passes s station) := by
  cases station <;> unfold passes <;> infer_instance

end ReversibleScreen
