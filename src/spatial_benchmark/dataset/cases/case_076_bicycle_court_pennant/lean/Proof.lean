import Spec

namespace BicycleCourt
open SpatialProofs

theorem selectedTip (e : Evidence) (w : PhotoWorld)
    (h : Admits e w) : e.tipBand.Contains w.tip := by
  rw [Evidence.tipBand, ← h.1]
  exact h.2.1

theorem signBelow (e : Evidence) (w : PhotoWorld) (sign : Mark)
    (h : Admits e w) (margin : (e.bottoms sign).hi < e.tipBand.lo) :
    w.bottoms sign < w.tip :=
  strictlySeparated (h.2.2 sign) (selectedTip e w h) margin

theorem signAbove (e : Evidence) (w : PhotoWorld) (sign : Mark)
    (h : Admits e w) (margin : e.tipBand.hi < (e.bottoms sign).lo) :
    w.tip < w.bottoms sign :=
  strictlySeparated (selectedTip e w h) (h.2.2 sign) margin

theorem signOrder (e : Evidence) (w : PhotoWorld) (lower higher : Mark)
    (h : Admits e w) (margin : (e.bottoms lower).hi < (e.bottoms higher).lo) :
    w.bottoms lower < w.bottoms higher :=
  strictlySeparated (h.2.2 lower) (h.2.2 higher) margin

theorem aboveFails (e : Evidence) (w : PhotoWorld) (target : Mark)
    (h : Admits e w) (margin : e.tipBand.hi < (e.bottoms target).lo) :
    ¬ option w target := by
  intro selected
  have up := signAbove e w target h margin
  have down := selected.1
  omega

theorem lowerFails (e : Evidence) (w : PhotoWorld) (target winner : Mark)
    (h : Admits e w)
    (winnerBelow : (e.bottoms winner).hi < e.tipBand.lo)
    (targetLower : (e.bottoms target).hi < (e.bottoms winner).lo) :
    ¬ option w target := by
  intro selected
  have low := signOrder e w target winner h targetLower
  have high := selected.2 winner (signBelow e w winner h winnerBelow)
  omega

end BicycleCourt
