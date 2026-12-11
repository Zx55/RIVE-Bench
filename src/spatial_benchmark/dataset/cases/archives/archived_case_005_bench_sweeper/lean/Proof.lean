import Spec

namespace BenchSweeper

theorem robustFit {observed edge : Rect} {bounds : UncertainMouth} {mouth : Rect}
     (hb : encloses observed edge) (hm : agrees bounds mouth)
     (hr : covers (innerMouth bounds) observed) : covers mouth edge := by
   obtain ⟨_, hin⟩ := hm
   unfold encloses at hin hb
   unfold covers at hr ⊢
   omega

theorem robustExclusion {observed edge : Rect} {bounds : UncertainMouth} {mouth : Rect}
     (hb : encloses observed edge) (hm : agrees bounds mouth)
     (horder : ordered edge)
     (hr : disjoint observed (outerMouth bounds)) : ¬ covers mouth edge := by
   obtain ⟨hout, _⟩ := hm
   unfold encloses at hout hb
   unfold ordered at horder
   unfold covers disjoint at *
   omega

end BenchSweeper
