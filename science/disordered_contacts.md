# Complete mixing with disordered stationary contacts

The [stationary-contact model](stationary_contacts.md) places independent depolarization at a fixed set of sites after each charged round. Regularly spaced contacts admit fast complete mixing. With random placement, a large region with no contacts can preserve input information even when the overall fraction of noisy sites is high.

## The disorder crossover

Fix the dimension $`d`$, the contact retention $`0\lt \eta\lt 1`$, the global error tolerance $`0\lt \epsilon\lt 1/2`$, and a constant $`0\lt p_0\lt 1`$. In the filled nearest-neighbor cube $`[L]^d`$ of $`n=L^d`$ qubits, let each site belong independently to the contact set $`S`$ with probability $`p_n\in[p_0,1]`$. Draw the contact set once and supply it to the circuit planner. For each map, optimize the depth of a fixed circuit with the same all-input, all-output half-diamond target and allowed gates as in the [model](model.md). Every gate or idle layer is followed by independent depolarization at the contacts. The circuit uses no extra qubits, measurements, resets, discarded outputs, or random choices during execution.

Write $`Q_n=-\ln(1-p_n)`$, with $`Q_n=\infty`$ at $`p_n=1`$. With probability tending to one over the contact map, uniformly for the stated $`p_n`$,

```math
D_{\min}(L,S,\eta,\epsilon)
=\Theta_{d,\eta,\epsilon,p_0}\!\left(
\max\left\{(\ln n)^{1/(d+1)},(\ln n/Q_n)^{1/d}\right\}\right).
```

The lower bound allows arbitrary unitary gates on the stated supports. The upper bound uses fixed Clifford gates and counts every routing and waiting round. At any fixed contact probability below one, the second term gives depth of order $`(\ln n)^{1/d}`$. A fixed-spacing periodic grid has depth of order $`(\ln n)^{1/(d+1)}`$. The crossover occurs at $`Q_n\asymp(\ln n)^{1/(d+1)}`$.

## Lower bound from causal exposure and empty regions

For any contact set, apply the [inverse-observable bound](stationary_contacts.md#throughput-and-causal-converses) with exposure $`\sum_{\ell=1}^D |C_i(\ell)\cap S|`$ for the forward cone of input $`i`$. This exposure is at most $`O_d(D^{d+1})`$, the full spacetime volume. Packing $`\Omega_d(n/(4D+1)^d)`$ disjoint cones as in the [uniform-noise converse](causal_bound.md) gives the floor $`D=\Omega_{d,\eta,\epsilon}((\ln n)^{1/(d+1)})`$ on every map.

Consider the range where $`(\ln n/Q_n)^{1/d}\ge(\ln n)^{1/(d+1)}`$. Take $`r=\lfloor c(\ln n/Q_n)^{1/d}\rfloor`$ for a fixed $`0\lt c\lt 1`$. For sufficiently large $`n`$, one can pack at least $`c_d n/r^d`$ disjoint $`r`$-cubes. Each is empty with probability $`e^{-Q_n r^d}\ge n^{-c^d}`$ independently of the others. Since $`r^d=O_{p_0}(\ln n)`$, the probability that none is empty is at most $`\exp[-\Omega_{d,p_0}(n^{1-c^d}/\ln n)]`$.

For a site at the center of such a cube, the forward cone misses every contact for depth less than $`r/3`$ at large $`r`$. Its inverse observable then has norm one and pulls back exactly to the input Pauli. On the all-plus input its normalized binary measurement gives a fixed sign, while on the tracial state it gives a fair bit. Thus the half-diamond error is at least $`1/2`$. This gives the second depth lower bound on those maps. No probability over gates or inputs is used.

## A deterministic circuit for blocks with enough contacts

Suppose the lattice is tiled by rectangles of side lengths from $`m`$ through $`2m`$ and every block of volume $`b`$ contains at least $`a b`$ contacts for some fixed $`a>0`$. The following works for any placement of those contacts within a block. Use the existing [coordinate-line Clifford sequence](geometric_construction.md#coordinate-line-recursion) of depth $`O_d(m)`$. During each of its $`2^d`$ checkpoints, expose every wire for at least $`k`$ rounds by using the following schedule.

1. Divide the wires into at most $`\lceil 1/a\rceil`$ batches, with each batch no larger than the number of contacts.
2. For each batch, assign the wires in it to distinct contacts. Extend this assignment to a permutation of all block sites and route it by disjoint nearest-neighbor SWAP layers.
3. Idle for $`k`$ rounds and run the SWAP layers in reverse order. The wire positions are restored before the next batch starts.

**Routing depth.** A rectangular grid supports any such permutation in $`O_d(m)`$ disjoint-SWAP layers. One path uses odd-even transposition sorting. For a product $`G\square H`$, represent the permutation as a bipartite multigraph from source $`H`$ fibers to destination $`H`$ fibers, with one edge for each wire. Each vertex has degree $`|G|`$, so Hall's theorem decomposes the multigraph into $`|G|`$ perfect matchings. Assign one position of $`G`$ to each matching. Route within each source copy of $`G`$ to this position, then along each copy of $`H`$ to the destination fiber, then within each destination copy of $`G`$ to the final positions. Routing on a product costs at most twice the depth on $`G`$ plus the depth on $`H`$. Inducting with one path as $`H`$ proves the depth bound for fixed $`d`$. This is the [routing-by-matchings construction](../references/RELATED_WORK.md#alon1994). All positions hold input wires throughout.

**Complete-channel guarantee.** At every checkpoint the contact exposure of a Pauli equals the sum of the visits of its supported wires. The return swaps restore the Pauli to its checkpoint support. During other Clifford layers the noise can only further damp the current Pauli. The [checkpoint-weight lemma](geometric_construction.md#lemma-checkpoint-weight) therefore bounds the eigenvalue of every nonidentity Pauli by $`\eta^{k\alpha^d b}`$ after undoing the ideal final Clifford in the analysis, where $`\alpha=1/10`$. For the block Pauli channel with error law $`P_b`$, the [Fourier identity](channel_distance.md) yields

```math
\chi^2(P_b\Vert U_b)\le
\exp\!\left[b\ln 4-2k(-\ln\eta)\alpha^d b\right].
```

Take $`k=\lceil C(1+\ln n/b)\rceil`$ for a constant $`C`$ large enough in terms of $`d,\eta,\epsilon`$. For $`n\ge2`$ we can choose it so that each right-hand side is at most $`n^{-2}\ln(1+4\epsilon^2)`$. The blocks run in parallel, with idle layers for any block that finishes its local schedule early. Those idle layers can only add attenuation. The [Pauli half-diamond distance and chi-square tensorization](channel_distance.md#lemma-chi-square-tensorization) then give total error at most $`\epsilon`$, including for inputs entangled across blocks and with a reference. The charged depth is $`O_{d,\eta,\epsilon,a}(m+1+\ln n/m^d)`$.

## Applying the circuit to random maps

Let $`m`$ be the ceiling of a sufficiently large constant times the maximum in the theorem. For $`p_n\ge p_0`$, this is $`O_{d,p_0}((\ln n)^{1/d})`$ and is smaller than $`L`$ for large $`n`$. Partition each axis into intervals of length $`m`$ and merge any shorter remainder into its predecessor. Use $`a=p_0/2`$ for the contact fraction. If $`p_n\lt 1`$, a Chernoff bound gives probability at most $`\exp[-bD_{\mathrm{KL}}(a\Vert p_n)]`$ that one block fails. Here $`D_{\mathrm{KL}}`$ is binary relative entropy using natural logarithms. The ratio $`D_{\mathrm{KL}}(a\Vert p)/[-\ln(1-p)]`$ has a positive lower bound over $`p\in[p_0,1)`$. It is positive and continuous there and tends to $`1-a`$ as $`p`$ tends to one. Since $`bQ_n\ge m^d Q_n`$ is at least a sufficiently large multiple of $`\ln n`$, a union bound over at most $`n`$ blocks gives success probability tending to one uniformly. All blocks satisfy the contact-density condition deterministically when $`p_n=1`$. Finally, $`m^{d+1}\ge\ln n`$ bounds the charged depth by $`O_{d,\eta,\epsilon,p_0}(m)`$ and completes the crossover proof.

The theorem uses the realized contact map for offline circuit design. It fixes the dimension, retention and global error, and assumes a contact probability bounded below. The finite [routing and contact checks](../verification/README.md#disordered-contacts) exercise explicit maps. Exact leading constants, uncalibrated or correlated maps, and probabilities tending to zero are separate problems.

## Comparing layouts at the same contact count

The same depth law holds for a uniformly random contact set of fixed size $`M`$ with $`p_n=M/n\ge p_0`$. For $`M\lt n`$, this model is the independent model conditioned on precisely $`M`$ successes. When $`np_n=M`$ is an integer, $`M`$ is a mode of the binomial distribution, so the conditioning event has probability at least $`1/(n+1)`$. In the upper bound one can choose the constant in $`m`$ to make the bad-map probability at most $`n^{-3}`$. The lower-bound failure in the empty-region regime already decays faster than this rate. Thus both bounds survive conditioning. The case $`M=n`$ is deterministic.

For example, when the lattice admits a regular grid with one contact per fixed $`A>1`$ sites, compare it to a uniformly random set of exactly $`n/A`$ contacts. With the same bath retention and target error, the periodic grid attains $`\Theta((\ln n)^{1/(d+1)})`$, while the random set requires $`\Theta((\ln n)^{1/d})`$ with high probability. The contact count and the tolerated error are identical. The random map has contact-free regions that are too large to be mixed at the periodic depth.

## Beyond positive density

For independent contact probabilities tending to zero and diverging expected count, the [sparse-contact law](extension.md) identifies the additional throughput constraint and the size of the largest relevant holes.
