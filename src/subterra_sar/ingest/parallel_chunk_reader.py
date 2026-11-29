"""Parallel byte-range chunk reader for HDF5 datasets (gzip+shuffle filters).

Rationale (measured 2026-11-29 from the dev sandbox against the presigned
CloudFront host): a single HTTPS connection sustains ~0.5 MiB/s, while 24
parallel range GETs sustain 4-8 MiB/s. h5py reads chunks strictly
sequentially, so we fetch the needed chunk byte-ranges in parallel and
decode the shuffle+deflate filters manually (filter_mask-aware), placing
each decoded chunk into the output window. Equivalence with h5py's own
reader is unit-tested against locally-written HDF5 files (including NaN
regions, partial edge chunks and unallocated chunks).
"""
from __future__ import annotations

import zlib
from concurrent.futures import ThreadPoolExecutor

import numpy as np


def _decode_chunk(buf, filter_mask, dtype, filter_ids):
    """Decode one HDF5 chunk buffer given its configured filter pipeline.

    filter_ids: list of HDF5 filter ids in pipeline order (2=shuffle,
    1=deflate), as configured on the dataset. filter_mask bit i set ==
    filter i NOT applied to this chunk (H5Dget_chunk_info semantics).
    Filters are undone in reverse pipeline order (HDF5 write order).
    """
    itemsize = np.dtype(dtype).itemsize
    for i, fid in reversed(list(enumerate(filter_ids))):
        if filter_mask & (1 << i):
            continue
        if fid == 1:  # H5Z_FILTER_DEFLATE
            buf = zlib.decompress(buf)
        elif fid == 2:  # H5Z_FILTER_SHUFFLE
            n = len(buf) // itemsize
            buf = (np.frombuffer(buf, dtype=np.uint8)[: n * itemsize]
                   .reshape(itemsize, n).T.tobytes())
    return np.frombuffer(buf, dtype=dtype)


def _filter_ids(h5dataset):
    """Configured filter pipeline ids, in pipeline order."""
    try:
        pl = h5dataset.id.get_create_plist()
        n = int(pl.get_nfilters())
        return [int(pl.get_filter(i)[0]) for i in range(n)]
    except Exception:  # noqa: BLE001
        return []


def fetch_ranges_http(url, ranges, workers=24, timeout=120):
    """Parallel byte-range GETs; returns list[bytes] in input order."""
    import requests

    def one(t):
        off, ln = t
        r = requests.get(url, headers={"Range": f"bytes={off}-{off + ln - 1}"},
                         timeout=timeout)
        if r.status_code not in (200, 206):
            raise RuntimeError(f"range GET {off}+{ln} -> HTTP {r.status_code}")
        return r.content

    with ThreadPoolExecutor(max_workers=workers) as ex:
        return list(ex.map(one, ranges))


def _chunk_map(h5dataset):
    """{(chunk_row, chunk_col): StoreInfo} for a chunked dataset."""
    n = int(h5dataset.id.get_num_chunks())
    out = {}
    for i in range(n):
        info = h5dataset.id.get_chunk_info(i)
        out[tuple(int(v) for v in info.chunk_offset)] = info
    return out


def read_dataset_window(h5file, ds_path, r0, r1, c0, c1, url=None,
                        fetch_ranges=None, workers=24):
    """Read [r0:r1, c0:c1] of a 2-D chunked dataset via parallel range GETs.

    fetch_ranges(list[(offset, size)]) -> list[bytes] is injectable for
    offline tests (e.g. reading from a local file). Defaults to parallel
    HTTPS against `url`.
    """
    ds = h5file[ds_path]
    if ds.chunks is None:
        raise ValueError(f"{ds_path} is not chunked")
    ch_r, ch_c = (int(v) for v in ds.chunks)
    nrows, ncols = (int(v) for v in ds.shape)
    r0, r1 = max(0, int(r0)), min(nrows, max(int(r0) + 1, int(r1)))
    c0, c1 = max(0, int(c0)), min(ncols, max(int(c0) + 1, int(c1)))
    grid = _chunk_map(ds)

    needed = []
    ranges = []
    for cr in range(r0 // ch_r, (r1 - 1) // ch_r + 1):
        for cc in range(c0 // ch_c, (c1 - 1) // ch_c + 1):
            info = grid.get((cr * ch_r, cc * ch_c))
            if info is None:
                continue  # unallocated -> fill value below
            needed.append((cr, cc, info))
            ranges.append((int(info.byte_offset), int(info.size)))

    out = np.full((r1 - r0, c1 - c0), float(ds.fillvalue[()]),
                  dtype=ds.dtype)
    if ranges:
        if fetch_ranges is None:
            if url is None:
                raise ValueError("need url or fetch_ranges")
            fetch_ranges = lambda rs: fetch_ranges_http(url, rs,  # noqa: E731
                                                        workers=workers)
        bufs = fetch_ranges(ranges)
        fids = _filter_ids(ds)
        for (cr, cc, info), buf in zip(needed, bufs):
            arr = _decode_chunk(buf, int(info.filter_mask), ds.dtype, fids)
            arr = arr.reshape(ch_r, ch_c)
            gr0, gr1 = cr * ch_r, min((cr + 1) * ch_r, nrows)
            gc0, gc1 = cc * ch_c, min((cc + 1) * ch_c, ncols)
            or0, or1 = max(r0, gr0) - r0, min(r1, gr1) - r0
            oc0, oc1 = max(c0, gc0) - c0, min(c1, gc1) - c0
            out[or0:or1, oc0:oc1] = (
                arr[max(r0, gr0) - gr0:min(r1, gr1) - gr0,
                    max(c0, gc0) - gc0:min(c1, gc1) - gc0])
    return out


def parallel_read_bbox(reader, bbox_utm, url, workers=24, fetch_ranges=None):
    """NisarGcovReader.read_bbox contract, but with parallel chunk GETs.

    `reader` must already be open on the presigned URL (plain https fs).
    Slice indices are computed from the coordinate axes BEFORE any dataset
    array is touched (same memory-bounded contract as the sequential path).
    """
    xmin, ymin, xmax, ymax = bbox_utm
    r0, r1 = reader._row_range(ymin, ymax)
    c0, c1 = reader._col_range(xmin, xmax)
    r0, r1 = max(0, r0), min(reader.shape[0], max(r0 + 1, r1))
    c0, c1 = max(0, c0), min(reader.shape[1], max(c0 + 1, c1))

    def rd(path):
        return read_dataset_window(reader._f, path, r0, r1, c0, c1,
                                   url=url, fetch_ranges=fetch_ranges,
                                   workers=workers)

    out = {
        "HH": rd(reader.paths["HH"]),
        "HV": rd(reader.paths["HV"]),
        "x": reader.x[c0:c1], "y": reader.y[r0:r1],
        "epsg": reader.epsg, "granule_id": reader.granule_id,
        "slice": (r0, r1, c0, c1), "source": reader.source,
    }
    if reader.paths["VV"] in reader._f:
        out["VV"] = rd(reader.paths["VV"])
    return out
