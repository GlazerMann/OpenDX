#!/usr/bin/env python3
"""Emit a small synthetic scalar field in OpenDX ASCII format to stdout."""

def main():
    n = 5
    print(f"object 1 class gridpositions counts {n} {n}")
    print("origin 0 0")
    print("delta 1 0")
    print("delta 0 1")
    print(f"object 2 class gridconnections counts {n} {n}")
    print('attribute "element type" string "quads"')
    print('attribute "ref" string "positions"')
    print(f"object 3 class array type float rank 0 items {n*n} data follows")
    for i in range(n):
        print(" ".join(str(i*i + j*j) for j in range(n)))
    print('attribute "dep" string "positions"')
    print("object 4 class field")
    print('component "positions" value 1')
    print('component "connections" value 2')
    print('component "data" value 3')
    print("end")


if __name__ == "__main__":
    main()
