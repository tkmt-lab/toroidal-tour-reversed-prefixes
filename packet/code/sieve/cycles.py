"""Exact finite permutations, including compressed physical board walks."""


def cycles(successor):
    visited = bytearray(len(successor))
    count = 0
    for start in range(len(visited)):
        if visited[start]:
            continue
        count += 1
        x = start
        while not visited[x]:
            visited[x] = 1
            x = successor[x]
        assert x == start
    return count


def lemma(h, n, s):
    # Sorted ranks are the integer columns themselves for a prefix.
    product = []
    for x in range(s):
        y = (x - h) % n
        while y >= s:
            y = (y - h) % n
        product.append((y + h) % s)
    return cycles(product)


def reverse_blocks(widths):
    end = sum(widths)
    successor = []
    for width in widths:
        end -= width
        successor.extend(range(end, end + width))
    return cycles(successor)


def trace_strips(width, steps, bottom):
    """Splice consecutive physical paths. One label per equal translation."""
    top = list(range(len(width)))
    count = mass = 0
    while top:
        if top[-1] == bottom[-1]:
            block = top.pop()
            bottom.pop()
            count += width[block]
            mass += width[block] * steps[block]
            continue
        # Cut the rightmost overlap on the shorter side. If the image is
        # longer we describe the same splice in the inverse permutation.
        source, target = top, bottom
        if width[top[-1]] < width[bottom[-1]]:
            source, target = bottom, top
        winner = source[-1]
        pivot = target.index(winner)
        suffix = target[pivot + 1:]
        lap = sum(width[b] for b in suffix)
        repeats = (width[winner] - 1) // lap
        if repeats:
            # A full lap restores the order. Each losing path visits the
            # winning strip once before leaving it.
            width[winner] -= repeats * lap
            for b in suffix:
                steps[b] += repeats * steps[winner]
            continue
        loser = target.pop()
        width[winner] -= width[loser]
        steps[loser] += steps[winner]
        target.insert(pivot + 1, loser)
        if width[winner] == 0:
            source.pop()
            target.pop(pivot)
    return count, mass


def board(h, n, s):
    """Direct physical walks between visits to diagonal h, with edge lengths."""
    assert 0 < s < h < n
    # At d=h, ordinary columns jump at once. At a reversed column the
    # diagonal decreases by 2 per reversed visit until it reaches d=1.
    # There are h forward arrivals at reversed columns, then one jump.
    pieces = []
    cuts = sorted({0, s - h % s, s})
    for lo, hi in zip(cuts, cuts[1:]):
        laps, dest = divmod(lo + h, s)
        pieces.append((lo, hi, dest - h, h + laps * (n - s) + 1))
    pieces.append((s, n, s - h, 1))
    width, steps, destinations = [], [], []
    for lo, hi, dest, cost in pieces:
        dest %= n
        while lo < hi:
            length = min(hi - lo, n - dest)
            destinations.append((dest, len(width)))
            width.append(length)
            steps.append(cost)
            lo += length
            dest = 0
    position = 0
    bottom = []
    for start, block in sorted(destinations):
        assert start == position
        position += width[block]
        bottom.append(block)
    assert position == n and sum(w*t for w, t in zip(width, steps)) == n*(h+1)
    result, mass = trace_strips(width, steps, bottom)
    assert mass == n*(h+1)
    return result
