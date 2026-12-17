import os
import sys

_table = bytearray(b'0' * 256)
_table[46] = 49  # '.' -> '1'
_table[83] = 49  # 'S' -> '1'
_table[69] = 49  # 'E' -> '1'
TABLE = bytes(_table)


def monotone(chunk, sr, sc, er, ec):
    """True if a path from S to E exists that only moves toward E.

    Such a path has exactly Manhattan length, which is a lower bound for
    any path, so it is a shortest path.  Rows are handled as big ints
    (one bit per cell, 1 for open) and horizontal reach within a row is
    closed by parallel-prefix doubling: the auxiliary mask m tracks runs
    of open cells long enough to justify each doubling step, so reach
    never jumps over a wall.
    """
    rows = chunk.split(b'\n')
    width = len(rows[0])
    dc = ec - sc
    reach = 1 << (width - 1 - sc)
    r = sr
    step_row = 1 if er > sr else -1
    limit = abs(dc)
    while True:
        open_bits = int(rows[r].translate(TABLE), 2)
        x = reach & open_bits
        if not x:
            return False
        m = open_bits
        step = 1
        if dc > 0:
            while step <= limit:
                x |= m & (x >> step)
                m &= m >> step
                step <<= 1
        elif dc < 0:
            while step <= limit:
                x |= m & (x << step)
                m &= m << step
                step <<= 1
        if r == er:
            return bool((x >> (width - 1 - ec)) & 1)
        reach = x
        r += step_row


def solve(chunk):
    nl = chunk.find(b'\n')
    stride = nl + 1 if nl >= 0 else len(chunk) + 1
    s = chunk.find(83)
    e = chunk.find(69)
    sr, sc = divmod(s, stride)
    er, ec = divmod(e, stride)
    man = abs(er - sr) + abs(ec - sc)
    if man == 1:
        return 1
    walls = chunk.count(35)
    if walls == 0:
        return man
    if man > 80 and len(chunk) > 4096 and walls * 5 < len(chunk) * 2:
        if monotone(chunk, sr, sc, er, ec):
            return man

    # Bidirectional breadth-first search, one level at a time, always
    # expanding the smaller frontier (the shallower side on a tie).
    # The grid keeps its newline separators and gains a wall row above
    # and below, so every neighbour index is in range and no move wraps
    # around an edge: left/right neighbours of edge cells are newlines
    # or padding, never cells of another row.  Visited cells are marked
    # in place, 'A' from the start side and 'B' from the exit side.
    # When an expanding cell touches a cell marked by the other side,
    # da + db + 1 is the shortest length: da/db are the two frontier
    # depths, and the first such contact cannot overstate the optimum
    # (any shorter path would have produced an earlier contact).
    grid = bytearray(b'#' * stride + chunk + b'#' * stride)
    s += stride
    e += stride
    grid[s] = 65
    grid[e] = 66
    fa = [s]
    fb = [e]
    da = 0
    db = 0
    while fa and fb:
        la = len(fa)
        lb = len(fb)
        if la < lb or (la == lb and da <= db):
            if la == 1:
                # Walk a lone frontier cell along its corridor without
                # allocating a list per level.
                u = fa[0]
                while True:
                    n = 0
                    w1 = w2 = w3 = w4 = 0
                    v = u - 1
                    c = grid[v]
                    if c == 46:
                        grid[v] = 65
                        n = 1
                        w1 = v
                    elif c == 66:
                        return da + db + 1
                    v = u + 1
                    c = grid[v]
                    if c == 46:
                        grid[v] = 65
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 66:
                        return da + db + 1
                    v = u - stride
                    c = grid[v]
                    if c == 46:
                        grid[v] = 65
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 66:
                        return da + db + 1
                    v = u + stride
                    c = grid[v]
                    if c == 46:
                        grid[v] = 65
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 66:
                        return da + db + 1
                    da += 1
                    if n == 1:
                        u = w1
                        continue
                    if n == 0:
                        fa = []
                    elif n == 2:
                        fa = [w1, w2]
                    elif n == 3:
                        fa = [w1, w2, w3]
                    else:
                        fa = [w1, w2, w3, w4]
                    break
                continue
            nxt = []
            ap = nxt.append
            for u in fa:
                v = u - 1
                c = grid[v]
                if c == 46:
                    grid[v] = 65
                    ap(v)
                elif c == 66:
                    return da + db + 1
                v = u + 1
                c = grid[v]
                if c == 46:
                    grid[v] = 65
                    ap(v)
                elif c == 66:
                    return da + db + 1
                v = u - stride
                c = grid[v]
                if c == 46:
                    grid[v] = 65
                    ap(v)
                elif c == 66:
                    return da + db + 1
                v = u + stride
                c = grid[v]
                if c == 46:
                    grid[v] = 65
                    ap(v)
                elif c == 66:
                    return da + db + 1
            fa = nxt
            da += 1
        else:
            if lb == 1:
                u = fb[0]
                while True:
                    n = 0
                    w1 = w2 = w3 = w4 = 0
                    v = u - 1
                    c = grid[v]
                    if c == 46:
                        grid[v] = 66
                        n = 1
                        w1 = v
                    elif c == 65:
                        return da + db + 1
                    v = u + 1
                    c = grid[v]
                    if c == 46:
                        grid[v] = 66
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 65:
                        return da + db + 1
                    v = u - stride
                    c = grid[v]
                    if c == 46:
                        grid[v] = 66
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 65:
                        return da + db + 1
                    v = u + stride
                    c = grid[v]
                    if c == 46:
                        grid[v] = 66
                        n += 1
                        if n == 1:
                            w1 = v
                        elif n == 2:
                            w2 = v
                        elif n == 3:
                            w3 = v
                        else:
                            w4 = v
                    elif c == 65:
                        return da + db + 1
                    db += 1
                    if n == 1:
                        u = w1
                        continue
                    if n == 0:
                        fb = []
                    elif n == 2:
                        fb = [w1, w2]
                    elif n == 3:
                        fb = [w1, w2, w3]
                    else:
                        fb = [w1, w2, w3, w4]
                    break
                continue
            nxt = []
            ap = nxt.append
            for u in fb:
                v = u - 1
                c = grid[v]
                if c == 46:
                    grid[v] = 66
                    ap(v)
                elif c == 65:
                    return da + db + 1
                v = u + 1
                c = grid[v]
                if c == 46:
                    grid[v] = 66
                    ap(v)
                elif c == 65:
                    return da + db + 1
                v = u - stride
                c = grid[v]
                if c == 46:
                    grid[v] = 66
                    ap(v)
                elif c == 65:
                    return da + db + 1
                v = u + stride
                c = grid[v]
                if c == 46:
                    grid[v] = 66
                    ap(v)
                elif c == 65:
                    return da + db + 1
            fb = nxt
            db += 1
    return -1


def main():
    if len(sys.argv) > 2:
        in_path, out_path = sys.argv[1], sys.argv[2]
    else:
        name = os.listdir('/input')[0]
        in_path = '/input/' + name
        out_path = '/output/' + name.rsplit('.', 1)[0] + '.out'
    with open(in_path, 'rb') as f:
        data = f.read()
    answers = []
    for chunk in data.split(b'\n\n'):
        if chunk.endswith(b'\n'):
            chunk = chunk[:-1]
        if chunk:
            answers.append(str(solve(chunk)))
    with open(out_path, 'w') as f:
        f.write('\n'.join(answers))
        f.write('\n')


if __name__ == '__main__':
    main()
