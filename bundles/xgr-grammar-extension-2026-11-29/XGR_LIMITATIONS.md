# XGR-1 limitations

1. Constructed list-transformation tasks. The declared alphabet A0 and the palette are
   operator-declared: the organism *chooses and admits* a primitive from a supplied palette;
   it does not invent `rot` from nothing. That is the honest scope of "grammar extension"
   in this study.
2. Every palette task needs the same primitive (rot(2)), so the adaptive choice has a unique
   correct answer. A task family needing several different primitives is not tested.
3. Depth 2 keeps the program space (361 / 400 / 484) small enough that a 300-evaluation
   budget is a meaningful test; deeper programs are not tested.
4. Two committed salts, three replicates each, one host. No external reviewer.
5. A declared-alphabet program can mimic the missing primitive on some tasks by coincidence;
   those solves are counted and are visible in the FIXED palette column.
