# Complete mixing with a vanishing density of contacts

On the [stationary-contact cube](stationary_contacts.md) let n=L^d, with fixed positive integer dimension d. Select each site independently with probability p=p_n, draw the map once and reveal it to the circuit planner. Assume p tends to zero and a=np tends to infinity. Fix retention η in (0,1) at each contact and error ε in (0,1/2). Every gate layer, including an idle layer, is charged and followed by depolarization at all contacts. All inputs and outputs count, with arbitrary reference entanglement. There are no clean work qubits, resets or measurements.

With probability tending to one over the map, the minimum depth for half-diamond distance at most ε from the completely mixed replacer satisfies

    D_min = Θ(max{1/p, (ln a / p)^(1/d)}).

Constants depend only on d, η and ε. The lower bound allows arbitrary disjoint local unitary gates each round. The upper bound uses a fixed Clifford circuit selected after observing the contacts. The probability is over placement, with no averaging of the channel error over maps. For contact probabilities bounded away from zero see the [dense regime](disordered_contacts.md).

## Two unavoidable costs

The contact count is at most 2a with probability tending to one by a binomial tail bound. Each contact use increases the rank of the normalized Choi state by a factor of at most four. The [throughput bound](stationary_contacts.md#throughput-and-causal-converses) thus forces depth Ω(1/p).

For the second bound take r=⌊(ln a/(4p))^(1/d)⌋. The ratio r/L tends to zero since ln a/a tends to zero. At least c_d n/r^d disjoint r-cubes fit, each empty independently with probability

    (1−p)^(r^d) ≥ exp(−2p r^d) ≥ a^(−1/2)

for large n. The expected number of empty cubes is Ω(√a/ln a), which diverges, and independence bounds the probability of none by the exponential of minus this expectation. An input Pauli at the center of an empty cube can be propagated by ideal unitary conjugation for depth below r/3 without encountering a contact. Its evolved observable has norm one and pulls back to that Pauli exactly. An input eigenstate gives a deterministic sign where the mixed replacer gives a fair sign, forcing error at least one half. This proves the second bound.

## A map event that permits missed wires

Put α=1/10 and β=α^d/(2·2^d). Call a wire uncovered if its path segment, defined below, contains no contact. We need at most β times the volume in uncovered wires **in every block**. No such restriction is imposed on the interior of a single segment.

Write H=max{1/p,(ln a/p)^(1/d)} and m=⌈C H⌉ for a sufficiently large fixed C. When m≤L, tile each coordinate by intervals of lengths between m and 2m, dividing the remainder as evenly as possible. When m>L take the whole cube as one block. In either case the side lengths are O(H). Each block has volume b at least ln n for all large n. Indeed ln a/p ≥ ln n since ln n=ln a+ln(1/p) and (1/p−1)ln a ≥ ln(1/p) eventually. The single whole cube also meets this bound.

Choose a constant A so large that exp(−A) ≤ β/8. In each block take a serpentine nearest-neighbor Hamiltonian path, obtained by traversing consecutive parallel slices in alternating directions. Partition it into J=⌊b/h⌋ disjoint consecutive pieces with h=⌈A/p⌉, distributing the remainder so lengths lie between h and 2h. This is possible eventually. In the whole-cube case b/h tends to infinity since a diverges. In the tiled case b/h is at least C^d ln a/(2A) for large n.

The empty-piece indicators are independent within a block and have probabilities at most exp(−A). A binomial Chernoff bound gives probability at most exp(−c_β J) that more than βJ/2 pieces are empty. Such a piece contains at most 2h wires, so the stated wire fraction follows outside this event. In the tiled case J ≥ C^d ln a/(4A) and there are at most a/(C^d ln a) blocks. Increase C so that the union bound tends to zero. For m>L only one block needs the estimate, with J tending to infinity. This argument works even when 1/p exceeds L. The long path then winds through the cube.

## Parallel returning sweeps

Use the [coordinate-line Clifford sequence](geometric_construction.md#coordinate-line-recursion) on each block. At every one of its 2^d checkpoints, perform the following sweep on all path pieces independently in parallel.

On a piece of length s alternate the two matchings of consecutive edges starting with (1,2),(3,4),… and then (2,3),(4,5),…. Exchange both qubits on every selected edge. After 2s rounds every input wire has visited every site twice and returned to its starting place. In the interior a wire continues in the same direction by the parity change of the matching. At a boundary it waits one round and reverses. The resulting cycle has 2s steps and each position occurs twice counting the locations **after** each layer. For s=1 both rounds are idle. Pad shorter schedules with idle rounds. The original checkpoint support is restored. All noise encountered during a sweep multiplies the current Pauli by scalar factors, with no recovery operation required.

Repeat the sweep k times per checkpoint for a fixed integer k chosen below. With the [checkpoint-weight lemma](geometric_construction.md#lemma-checkpoint-weight), every nonidentity block Pauli has total weight at least α^d b over the checkpoints. Discarding all uncovered positions from each of these counts leaves total weight at least

    α^d b − 2^d β b = α^d b/2.

Every covered supported wire visits at least one contact twice per sweep. Consequently its block Pauli coefficient after the entire circuit, with the ideal Clifford removed analytically, has magnitude at most η^(k α^d b) for every nonidentity Pauli. The other noisy layers can only reduce this bound.

By the [Pauli channel distance formula](channel_distance.md), the block chi-square divergence from a uniform Pauli error is at most

    exp[b (ln 4 − 2k α^d ln(1/η))].

Choose k large enough that the parenthesis is at most −3. Since b ≥ ln n the divergence is at most n⁻³. Product noise on parallel blocks multiplies one plus these divergences. The full half-diamond error is bounded by half the square root of exp(n⁻²)−1, eventually below ε. Idle padding on the shorter blocks is included and cannot worsen this comparison.

Block Clifford depth is O_d(H) by the coordinate construction. Each returning sweep takes at most 4h layers including padding and there are k·2^d sweeps. All blocks run in parallel. This proves the upper bound. The earlier dense-contact routing would incur overhead from repeatedly assigning wires to a small number of contacts. The new calculation instead uses aggregate Pauli support and does not require every wire to visit a bath.

[Overview](../README.md) · [Periodic contacts](stationary_contacts.md) · [Random contacts bounded away from zero](disordered_contacts.md)
