# One Array, Many Pieces

Back in 2014, I spent two blogs on data that comes in pieces: one on
[running in parallel](../vtk-python-4/vtk-python-4.md) and one on
[composite datasets](../vtk-python-5/vtk-python-5.md). Both used
`dataset_adapter`, which is now deprecated, so it's time for a redo. My
[last blog](../vtk-datasets-in-python/vtk-datasets-in-python.md) ended with a
collection of datasets whose cell data acted like one array. This blog is
about that array.

Data comes in pieces for two reasons. Some of it is made of different parts,
like the blocks of a multiblock dataset. And some of it is one mesh cut into
partitions, so that many threads or many MPI ranks can work on it. VTK stores
both as composite datasets, and Python sees both the same way.

## Pieces

Let's cut the wavelet into four pieces. VTK sources and filters can produce
a piece of their output on request. That's how parallel pipelines work.

```python
>>> import numpy as np
>>> from vtkmodules import vtkCommonDataModel as data_model
>>> from vtkmodules import vtkImagingCore as imaging_core
>>> from vtkmodules.util import functions
>>> def piece(i, n):
...     w = imaging_core.vtkRTAnalyticSource()
...     w.UpdatePiece(i, n, 0)
...     return w.GetOutput()
>>> pieces = data_model.vtkPartitionedDataSet()
>>> for i in range(4):
...     pieces.append(piece(i, 4))
>>> [p.extent for p in pieces]
[(-10, 10, -10, 0, -10, 0), (-10, 10, 0, 10, -10, 0), (-10, 10, -10, 0, 0, 10), (-10, 10, 0, 10, 0, 10)]
```

Each piece is a quarter of the image, cut in y and z. The point data of the
partitioned dataset holds one array per name, the same as for a single
dataset:

```python
>>> rtdata = pieces.point_data['RTData']
>>> rtdata
VTKPartitionedArray(shape=(10164,), dtype=float32, blocks=4)
>>> [a.shape for a in rtdata.arrays]
[(2541,), (2541,), (2541,), (2541,)]
>>> rtdata.min(), rtdata.max()
(np.float64(37.35310363769531), np.float64(276.8288269042969))
```

`rtdata` is a `VTKPartitionedArray`. It doesn't copy the pieces into one
array. `arrays` holds each piece's own array, and the partitioned array
presents them as one. Its min and max are those of the whole wavelet.

## One array

Math works piece by piece, and the result is partitioned too:

```python
>>> z = (rtdata - rtdata.mean()) / rtdata.std()
>>> z
VTKPartitionedArray(shape=(10164,), dtype=float64, blocks=4)
>>> pieces.point_data['z'] = z
>>> pieces.GetPartition(2).point_data.keys()
('RTData', 'z')
>>> functions.gradient(rtdata)
VTKPartitionedArray(shape=(10164, 3), dtype=float64, blocks=4)
```

Assigning `z` back gives each piece its own part, and `functions` works on
partitioned arrays like it does on any other. A numpy function without a
partitioned version still works, but it tells you what it's doing:

```python
>>> np.median(rtdata)
np.float32(153.3954)
```

with a warning that "numpy.median() is not optimized for VTKPartitionedArray;
all blocks will be materialized into a single array". For a big array, that
is a copy of everything.

## Shared points

Here is something to watch out for:

```python
>>> w = imaging_core.vtkRTAnalyticSource()()
>>> rtdata.size, w.number_of_points
(10164, 9261)
>>> functions.volume(pieces).sum()
np.float64(8000.0)
```

Pieces of a mesh share the points on their boundaries, so the four pieces
have 903 more points than the whole. The min and max don't care, but a sum or
a mean over point data counts the shared points more than once. Cells are not
shared, so the pieces' volumes add up to the whole box.

Also, anything that looks at neighbors, such as `gradient()`, only sees one
piece at a time. At the boundaries between pieces, the result differs from
the whole mesh's, unless the pieces have ghost cells.

TODO(Berk): the reductions in `functions` don't look at ghost arrays
(DUPLICATEPOINT, HIDDENCELL) today. A sentence on ghost cells, or wait for a
fix?

## Holes

Not every piece has to have every array. With blocks, this is common: a
reader's parts often have different arrays. Let's give one piece an array of
its own:

```python
>>> pieces.GetPartition(1).point_data['flag'] = 1
>>> flag = pieces.point_data['flag']
>>> flag.arrays
[NoneArray, VTKAOSArray(shape=(2541,), dtype=int64), NoneArray, NoneArray]
>>> flag.sum()
np.float64(2541.0)
>>> (flag * 2).arrays
[NoneArray, VTKAOSArray(shape=(2541,), dtype=int64), NoneArray, NoneArray]
```

The pieces without the array get a `NoneArray` placeholder. Math skips them,
and so do reductions.

## One answer per piece

Sometimes you want one answer per piece, not one for all of them. `functions`
has per-block versions of its reductions (`sum_per_block()`,
`max_per_block()`, `mean_per_block()` and so on):

```python
>>> functions.max_per_block(rtdata).arrays
[np.float32(276.82883), np.float32(266.57025), np.float32(276.82883), np.float32(266.57025)]
```

TODO(Berk): printing `functions.max_per_block(rtdata)` itself raises
`IndexError` in its repr (a bug, in the array TODOs), hence the `.arrays`.

## Many ranks

Now let's do the same on MPI ranks. Each rank makes its own piece with the
same `piece()` function, and holds a partitioned dataset with just that
piece:

```python
import numpy as np
from vtkmodules import vtkCommonDataModel as data_model
from vtkmodules import vtkImagingCore as imaging_core
from vtkmodules import vtkParallelCore as parallel_core
from vtkmodules.util import functions

def piece(i, n):
    w = imaging_core.vtkRTAnalyticSource()
    w.UpdatePiece(i, n, 0)
    return w.GetOutput()

controller = parallel_core.vtkMultiProcessController.GetGlobalController()
rank = controller.GetLocalProcessId()
size = controller.GetNumberOfProcesses()

pieces = data_model.vtkPartitionedDataSet()
pieces.append(piece(rank, size))
rtdata = pieces.point_data['RTData']
vol = functions.volume(pieces)
print(f"rank {rank}: max {np.max(rtdata):.2f} of {functions.max(rtdata):.2f}, "
      f"volume {vol.sum():.0f} of {functions.sum(vol):.0f}")
```

As in 2014, `pvtkpython` sets up the global controller for us:

```
$ mpiexec -n 4 pvtkpython pieces.py
rank 0: max 276.83 of 276.83, volume 2000 of 8000
rank 1: max 266.57 of 276.83, volume 2000 of 8000
rank 2: max 276.83 of 276.83, volume 2000 of 8000
rank 3: max 266.57 of 276.83, volume 2000 of 8000
```

(Sorted; the ranks print in whatever order they finish.) The two numbers on
each line are the point of this example. `np.max()` and `vol.sum()` are numpy
reductions, and they see what this rank has. `functions.max()` and
`functions.sum()` see what everyone has: they reduce across all ranks through
VTK's global controller, with mpi4py underneath. Run the same script without
`mpiexec` and both numbers are the whole wavelet's.

So numpy reductions are local, and the reductions in `functions` are global.
Arithmetic, ufuncs and the mesh functions are per piece anyway, so the same
code runs on one process or on many.

TODO(Berk): where do readers get a VTK with MPI? The global reductions need
VTK built with MPI and its mpi4py module (`VTK::ParallelMPI4Py`). Also, in a
build with MPI but without that module, `functions` reductions silently stay
local on every rank (a bug, in the array TODOs); worth a warning until fixed.

TODO(Berk): don't show boolean masks (`a[a > 250]`) until the int8 comparison
bug is fixed: they index as integers and give wrong results silently.

TODO(Berk): next-post teaser.

TODO(Berk): thanks. `vtk_partitioned_array.py` and the parallel parts of
`functions` history.
