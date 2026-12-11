# Light strip through two masks

**Question.** Which strips on the receiver can be lit along their whole length? A point is lit if a straight ray reaches it from any point on the emitting strip through an opening in each mask.

**Options.** Strip A, Strip B, Strip C, Strip D. Intended tag is illumination. The 2D drawing plane is the shared height of the long emitter, exposed openings, and sensor strips. Emitter x=0 with base y in [-2,2] and twin y in [-5,-1]. Near positions x=4 with apertures [-6,-2] and [2,6]; far positions x=8 with apertures [-4,-1] and [4,8]. Receiver x=12. Both masks exclude outside bypass over the complete attempted ray rectangle.

**Released views.** Installed plane with asymmetric station notches and emitting strip span, near mask surveyed separately, far mask and candidate receiver surveyed together. Include blank mounting slots and inactive hardware beyond physical mask extensions. Supplemental crop shows a detached spare mask with different connector mounts.

**Check.** For every target t solve for the same source coordinate u, with near coordinate (2u+t)/3 and far coordinate (u+2t)/3. Eliminate u by comparing affine bounds and union the feasible target intervals. Base open bands (-8,-2) and (5,13). Twin (-7,1) and (8,14). A=[-5,-4], B=[6,7], C=[-1,0], D=[10,11]. Keys ABD and ACD. The dressed captures use enlarged source rulers for the ±3 px measurement check. A center ray misses A in the base even though the finite emitter illuminates the whole strip.
