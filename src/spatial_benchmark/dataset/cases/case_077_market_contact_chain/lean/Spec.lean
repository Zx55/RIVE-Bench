import SpatialProofs

namespace MarketChain

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

inductive Ledger where
  | dark | pale
  deriving DecidableEq

structure World where
  runner : Mark → Mark
  padTop : Mark → Int
  footBottom : Ledger → Int

def belowRunner : Mark → Ledger
  | .a | .b => .dark
  | .c | .d => .pale

def padTouches (w : World) (runner : Mark) : Prop := w.padTop runner = 1140

def onPaving (w : World) (ledger : Ledger) : Prop := w.footBottom ledger = 0

def afterRemoval (w : World) (tray : Mark) : Prop :=
  padTouches w (w.runner tray) ∧ onPaving w (belowRunner (w.runner tray))

instance (w : World) (tray : Mark) : Decidable (afterRemoval w tray) := by
  unfold afterRemoval padTouches onPaving
  infer_instance

structure Evidence where
  runner : Mark → Mark
  touching : Mark → Bool
  grounded : Ledger → Bool

def Admits (e : Evidence) (w : World) : Prop :=
  w.runner = e.runner ∧
  (∀ rail, padTouches w rail ↔ e.touching rail = true) ∧
  (∀ ledger, onPaving w ledger ↔ e.grounded ledger = true)

def supported (e : Evidence) (tray : Mark) : Prop :=
  e.touching (e.runner tray) = true ∧ e.grounded (belowRunner (e.runner tray)) = true

instance (e : Evidence) (tray : Mark) : Decidable (supported e tray) := by
  unfold supported
  infer_instance

end MarketChain
