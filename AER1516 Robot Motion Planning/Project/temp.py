def longestDiverseString(a, b, c):
    """
    :type a: int
    :type b: int
    :type c: int
    :rtype: str
    """
    rt = ""
    d1 = {"x": a, "y": b, "z": c}
    d2 = {"x": "a", "y": "b", "z": "c"}

    if b > a:
        d1["x"], d1["y"] = d1["y"], d1["x"]
        d2["x"], d2["y"] = d2["y"], d2["x"]

    if c > a:
        d1["x"], d1["z"] = d1["z"], d1["x"]
        d2["x"], d2["z"] = d2["z"], d2["x"]

    while [x for x in d1.values()].count(0) < 2:
        if d1["x"] > 0:
            if d1["x"] // 2:
                rt += d2["x"]
                d1["x"] -= 1
            rt += d2["x"]
            d1["x"] -= 1

        if d1["y"] > 0:
            if d1["y"] // 2:
                rt += d2["y"]
                d1["y"] -= 1
            rt += d2["y"]
            d1["y"] -= 1

        else:
            if d1["z"] > 0:
                if d1["z"] // 2:
                    rt += d2["z"]
                    d1["z"] -= 1
                rt += d2["z"]
                d1["z"] -= 1
    print(d1)
    k = [key for key, value in d1.items() if value != 0]
    print(k)
    if k and (not rt or rt[-1] != d1[k[0]]):
        k = k[0]
        if d1[k] // 2:
            rt += d2[k]
            d1[k] -= 1
        rt += d2[k]
        d1[k] -= 1

    return rt

print(longestDiverseString(0, 0, 1))