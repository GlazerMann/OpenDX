#!/usr/bin/env python3
"""Generate small, deterministic HDF5 fixtures for tests or manual exploration."""
import argparse
from pathlib import Path

import h5py
import numpy as np


def generate(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with h5py.File(directory / "grid.h5", "w") as f:
        for name, dtype in [("integer", np.int32), ("float", np.float32),
                            ("double", np.float64)]:
            data = np.arange(12, dtype=dtype).reshape(3, 4)
            d = f.create_dataset(name, data=data, chunks=(1, 4), compression="gzip")
            d.attrs["origin"] = np.array([10., 20.], dtype=np.float32)
            d.attrs["delta"] = np.array([2., 3.], dtype=np.float32)
    with h5py.File(directory / "species.h5", "w") as f:
        d = f.create_dataset("particles", data=np.arange(60, dtype=np.float32).reshape(10, 6))
        d.attrs["numSpatialDims"] = np.int32(3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    generate(args.directory)
