"""Finite mesh routing, contact exposure, and empty-cone checks."""

from itertools import chain, permutations, product, zip_longest
from math import prod
from random import Random

from run_all import require


def line_route(destinations):
    """Plan an odd-even transposition sort of the wire destinations."""
    labels = list(destinations)
    layers = []
    for tick in range(len(labels)):
        swaps = []
        for left in range(tick % 2, len(labels) - 1, 2):
            right = left + 1
            if labels[left] > labels[right]:
                labels[left], labels[right] = labels[right], labels[left]
                swaps.append((left, right))
        layers.append(tuple(swaps))
    return tuple(layers)


def fiber_matchings(destinations, fiber_size):
    """Color the edges of a regular bipartite source/destination multigraph."""
    fibers = len(destinations) // fiber_size
    available = [
        set(range(source * fiber_size, (source + 1) * fiber_size))
        for source in range(fibers)
    ]
    colors = [-1] * len(destinations)

    def augment(source, visited, owner):
        for wire in sorted(available[source]):
            target = destinations[wire] // fiber_size
            if target in visited:
                continue
            visited.add(target)
            prior = owner.get(target)
            if prior is None or augment(prior // fiber_size, visited, owner):
                owner[target] = wire
                return True
        return False

    for color in range(fiber_size):
        owner = {}
        for source in range(fibers):
            if not augment(source, set(), owner):
                raise AssertionError("Regular fiber graph has no perfect matching")
        for wire in owner.values():
            available[wire // fiber_size].remove(wire)
            colors[wire] = color
    return colors


def parallel_routes(routes, sites):
    """Map local layer indices to disjoint physical fibers and run in parallel."""
    layers = []
    for parallel in zip_longest(*routes, fillvalue=()):
        layers.append(tuple(
            (fiber[left], fiber[right])
            for fiber, layer in zip(sites, parallel)
            for left, right in layer
        ))
    return tuple(layers)


def mesh_route(shape, destinations):
    """Route a full wire permutation on a filled rectangular mesh."""
    if len(shape) == 1:
        return line_route(destinations)

    outer, inner = shape[0], shape[1:]
    width = prod(inner)
    rows = [tuple(range(row * width, (row + 1) * width)) for row in range(outer)]
    columns = [tuple(row * width + column for row in range(outer)) for column in range(width)]
    colors = fiber_matchings(destinations, width)
    targets_by_color = [[] for _ in columns]
    wires_by_target = [[None] * width for _ in rows]

    for row in rows:
        for wire in row:
            color = colors[wire]
            target_row, target_column = divmod(destinations[wire], width)
            targets_by_color[color].append(target_row)
            wires_by_target[target_row][color] = target_column

    first = [mesh_route(inner, [colors[wire] for wire in row]) for row in rows]
    middle = [line_route(targets) for targets in targets_by_color]
    last = [mesh_route(inner, targets) for targets in wires_by_target]
    return (
        parallel_routes(first, rows)
        + parallel_routes(middle, columns)
        + parallel_routes(last, rows)
    )


def mesh_positions(shape):
    return tuple(product(*(range(length) for length in shape)))


def simulate(positions, layers, contacts=()):
    """Track wire positions and count actual noise after every charged layer."""
    tokens = list(range(len(positions)))
    visits = [0] * len(positions)
    for layer in layers:
        used = set()
        for left, right in layer:
            if left in used or right in used:
                raise AssertionError("Layer is not a matching")
            separation = sum(abs(a - b) for a, b in zip(positions[left], positions[right]))
            if separation != 1:
                raise AssertionError("Layer uses a nonlocal SWAP")
            used.update((left, right))
            tokens[left], tokens[right] = tokens[right], tokens[left]
        for contact in contacts:
            visits[tokens[contact]] += 1
    return tokens, visits


def checkpoint(shape, contacts, dwell):
    """Fit each wire batch into contacts, idle, and restore its addresses."""
    sites = tuple(range(prod(shape)))
    remaining_sites = tuple(site for site in sites if site not in contacts)
    layers = []
    for start in range(0, len(sites), len(contacts)):
        batch = sites[start:start + len(contacts)]
        assignment = dict(zip(batch, contacts))
        unused = iter(tuple(contacts[len(batch):]) + remaining_sites)
        destinations = [assignment[wire] if wire in assignment else next(unused) for wire in sites]
        route = mesh_route(shape, destinations)
        layers.extend(chain(route, ((),) * dwell, reversed(route)))
    return tuple(layers)


def zero_contact_depth(positions, center, contacts):
    """Largest radius about the center containing no contact."""
    point = positions[center]
    closest = min(sum(abs(a - b) for a, b in zip(point, positions[c])) for c in contacts)
    return closest - 1


def axis_tiles(side, minimum):
    """Partition an axis and merge a final shorter interval into its predecessor."""
    intervals = [range(start, min(start + minimum, side)) for start in range(0, side, minimum)]
    if len(intervals[-1]) < minimum:
        intervals[-2:] = [range(intervals[-2].start, side)]
    return intervals


def run_checks():
    shape = (2, 3)
    positions = mesh_positions(shape)
    depth = 0
    for destinations in permutations(range(len(positions))):
        route = mesh_route(shape, destinations)
        tokens, _ = simulate(positions, route)
        require(all(destinations[token] == site for site, token in enumerate(tokens)), "Mesh route missed its destinations")
        depth = max(depth, len(route))
    require(depth == 8, "The 2-by-3 routing depth changed")

    rng = Random(149)
    for shape_3d in ((2, 2, 2), (2, 3, 2)):
        positions_3d = mesh_positions(shape_3d)
        for _ in range(32):
            targets = list(range(len(positions_3d)))
            rng.shuffle(targets)
            tokens, _ = simulate(positions_3d, mesh_route(shape_3d, targets))
            require(all(targets[token] == site for site, token in enumerate(tokens)), "3D mesh route missed its destinations")

    contacts, dwell = (0, 1), 3
    layers = checkpoint(shape, contacts, dwell)
    tokens, visits = simulate(positions, layers, contacts)
    require(tokens == list(range(len(positions))), "Checkpoint did not restore the wire positions")
    require(min(visits) >= dwell, "A wire missed its guaranteed noise exposure")
    require(visits == [45, 33, 6, 12, 12, 6], "Finite exposure counts changed")
    require(sum(visits) == len(contacts) * len(layers), "A charged contact round was not counted")

    retention = 0.65
    pauli_laws = []
    for count in visits:
        qubit_retention = retention ** count
        identity = (1 + 3 * qubit_retention) / 4
        other = (1 - qubit_retention) / 4
        pauli_laws.append((identity, other, other, other))
    probabilities = [prod(weights) for weights in product(*pauli_laws)]
    uniform = 1 / len(probabilities)
    half_diamond = sum(abs(probability - uniform) for probability in probabilities) / 2
    require(abs(half_diamond - 0.08164674685512743) < 1e-13, "Checkpoint half-diamond distance changed")

    box = mesh_positions((5, 5))
    center = box.index((2, 2))
    boundary_contacts = tuple(site for site, point in enumerate(box) if 0 in point or 4 in point)
    distributed_contacts = tuple(site for site, point in enumerate(box) if 3 not in point)
    require(len(boundary_contacts) == len(distributed_contacts), "The two maps have different contact counts")
    require(zero_contact_depth(box, center, boundary_contacts) == 1, "The boundary layout lost its empty cone")
    require(center in distributed_contacts, "The distributed layout lost its central contact")

    edge_tilings = 0
    for side in range(2, 31):
        for minimum in range(1, side + 1):
            tiles = axis_tiles(side, minimum)
            require(list(chain.from_iterable(tiles)) == list(range(side)), "The axis tiling lost a site")
            require(all(minimum <= len(tile) < 2 * minimum for tile in tiles), "Invalid edge tile length")
            edge_tilings += 1

    return {
        "exhaustive_2_by_3_permutations": 720,
        "max_one_way_depth": depth,
        "sampled_3d_permutations": 64,
        "clustered_contacts": list(contacts),
        "checkpoint_rounds": len(layers),
        "wire_contact_visits": visits,
        "checkpoint_half_diamond": half_diamond,
        "contact_free_center_depth": 1,
        "contact_count_in_equal_count_comparison": len(boundary_contacts),
        "edge_tilings_checked": edge_tilings,
    }
