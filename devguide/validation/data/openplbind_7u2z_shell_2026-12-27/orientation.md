# Orientation control for the written Vina maps

The [receptor check](protocol.md) found equal O–H directions for all
three waters. This separate follow-up asks whether changing only those
directions changes the maps written by the pinned Vina 1.2.7 build.

Use the archived dry receptor as a positive control for a change in
water inventory. Compare the checked three-water receptor against
one deliberately perturbed copy of its exported coordinates. Rotate
each pair of H atoms about its own oxygen around the laboratory x axis
by +90°, 180° and −90° in H/501, H/556 and H/565 order. These rotations
test sensitivity and have no chemical preference. Verify all six H move,
internal distances are conserved and every other ATOM field is unchanged.

Set the same rigid L7C input before calculating each set of maps. Keep
the registered center and requested lengths, Vina scoring, 0.375 Å
spacing, seed 7126 and one CPU. Require even voxel counts for writing
the grids. This export option can extend the original grid. Compare
complete matching headers, finite arrays, file hashes, numbers of
different grid points and maximum absolute differences for every map.

Report equality only at written precision. A null result is informative
only if removing the waters changes map values. Neither equality nor
differences predict a ranking, establish physical water orientations or
justify a binding affinity claim. No pose scoring, optimization or
search belongs to this control.
