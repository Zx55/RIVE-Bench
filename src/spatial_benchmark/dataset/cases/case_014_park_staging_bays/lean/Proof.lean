import Spec

namespace ParkStaging

-- For a simple loop, every proper transverse crossing toggles the side.
def afterCount (side : Bool) (count : Nat) : Bool :=
  if count % 2 = 1 then !side else side

theorem toggle (side : Bool) (count : Nat) :
    afterCount side (count + 1) = !afterCount side count := by
  unfold afterCount
  have opposite : (count + 1) % 2 = 1 ↔ ¬ count % 2 = 1 := by omega
  cases side <;> by_cases h : count % 2 = 1 <;> simp [opposite, h]

theorem socket_of_reads {source : Evidence} {world : State}
    (h : Compatible source world) (oddCount : odd source.registeredCrossings = true) :
    socketInside world = true := by
  unfold socketInside odd at *
  simpa [h.walkway.length_eq] using oddCount

theorem one_bank_cut {source : Evidence} {world : State} {bay : Bay}
    (h : Compatible source world) (order : InBank source bay) : bayInside world bay = true := by
  rcases h.bank with ⟨left, right, list, lb, rb⟩
  have bc := h.centers bay
  unfold InBank at order
  unfold Band.contains at lb rb bc
  have before : left < world.center bay := by omega
  have after : ¬ right < world.center bay := by omega
  simp [bayInside, odd, list, before, after]

theorem two_bank_cuts {source : Evidence} {world : State} {bay : Bay}
    (h : Compatible source world) (order : PastBank source bay) : bayInside world bay = false := by
  rcases h.bank with ⟨left, right, list, lb, rb⟩
  have bc := h.centers bay
  unfold PastBank at order
  unfold Band.contains at lb rb bc
  have a : left < world.center bay := by omega
  have b : right < world.center bay := by omega
  simp [bayInside, odd, list, a, b]

theorem accepts {source : Evidence} {world : State} {bay : Bay}
    (h : Compatible source world) (oddCount : odd source.registeredCrossings = true)
    (order : InBank source bay) (height : 0 < (source.clearance bay).lo) : Qualifies world bay := by
  have hb := h.beam bay
  unfold Band.contains at hb
  exact ⟨(socket_of_reads h oddCount).trans (one_bank_cut h order).symm, by omega⟩

theorem too_low {source : Evidence} {world : State} {bay : Bay}
    (h : Compatible source world) (height : (source.clearance bay).hi ≤ 0) : ¬ Qualifies world bay := by
  intro verdict
  have hb := h.beam bay
  unfold Band.contains at hb
  have bad := verdict.2
  omega

theorem opposite_side {source : Evidence} {world : State} {bay : Bay}
    (h : Compatible source world) (oddCount : odd source.registeredCrossings = true)
    (order : PastBank source bay) : ¬ Qualifies world bay := by
  intro verdict
  have yes := socket_of_reads h oddCount
  have no := two_bank_cuts h order
  have bad : true = false := yes.symm.trans (verdict.1.trans no)
  contradiction

end ParkStaging
