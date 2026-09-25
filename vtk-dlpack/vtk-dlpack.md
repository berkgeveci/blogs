# VTK, PyTorch and DLPack

TODO(Berk): PARKED on 2026-09-25, out of the current series: VTK's DLPack
support needs more work before it gets a blog (you called it half-baked).
When it's scheduled, fix the opening ("In my last blog" points to the memory
post) and the teaser, and rerun the examples.

TODO(Berk): two bugs to fix before publishing, both found while writing this
(details in `~/Work/Obsidian/VTK-ARRAY-TODOS.md`; fixed on branch
`dlpack-shutdown-and-metal`, publish once that merges):
(1) a PyTorch tensor exported from a VTK array that is still alive when Python
exits segfaults at shutdown (the export deleter is a ctypes callback that runs
after the interpreter is gone);
(2) importing a PyTorch Metal (MPS) tensor returns garbage values without an
error. With the fix, Metal tensors are refused with a clear error (see the
fine print).

In my [last blog](../vtk-arrays-memory/vtk-arrays-memory.md), I asked who owns
the memory when VTK and numpy share it. VTK and numpy work that out through
Python's buffer protocol. PyTorch, JAX and CuPy speak a different language:
[DLPack](https://dmlc.github.io/dlpack/latest/). As of
TODO(Berk): VTK version (the Python side was merged on 2026-09-24), so does
VTK.

DLPack is a small C struct that describes a tensor (a pointer, a shape,
strides, a data type and a device) plus a deleter. The consumer calls the
deleter when it is done with the memory. So the "who owns this memory"
question has an answer built into the protocol: the producer does, until the
consumer says it's done. Let's see it in action.

## From VTK to PyTorch

```python
>>> import gc
>>> import torch
>>> from vtkmodules import vtkImagingCore as imaging_core
>>> from vtkmodules.util.dlpack_support import DLPackArray, dlpack_to_vtk
>>> w = imaging_core.vtkRTAnalyticSource()()
>>> rtdata = w.point_data['RTData']
>>> t = torch.from_dlpack(DLPackArray(rtdata))
>>> t.shape, t.dtype, t.device
(torch.Size([9261, 1]), torch.float32, device(type='cpu'))
>>> t[0, 0] = 0
>>> rtdata[0]
np.float32(0.0)
```

A few things to note:

* No copy. The tensor points at VTK's memory, so a write through PyTorch shows
  up in the VTK array.
* The tensor is 2-D, `(tuples, components)`, which is how VTK lays out the
  array. Single-component arrays get a trailing 1. Reshape on the PyTorch side
  if you want 1-D.
* We had to wrap the array in `DLPackArray`. VTK arrays don't implement
  `__dlpack__` themselves yet, and `torch.from_dlpack(rtdata)` fails with a
  rather confusing complaint about an invalid capsule.

Now, who owns the memory? VTK does. But the tensor holds on to the VTK array,
so we can throw everything else away:

```python
>>> second = float(t[1, 0])
>>> del w, rtdata
>>> gc.collect() >= 0
True
>>> float(t[1, 0]) == second
True
```

The array lives exactly as long as PyTorch needs it.

## From PyTorch to VTK

The other direction is `dlpack_to_vtk()`:

```python
>>> x = torch.linspace(0, 1, 5)
>>> arr = dlpack_to_vtk(x, name='x')
>>> arr
VTKAOSArray(shape=(5,), dtype=float32)
>>> x[0] = 42
>>> arr[0]
np.float32(42.0)
>>> del x
>>> gc.collect() >= 0
True
>>> arr[0]
np.float32(42.0)
```

Same idea in reverse. `arr` is an ordinary VTK array (with all the numpy
behavior from the [earlier blogs](../vtk-arrays-in-python/vtk-arrays-in-python.md))
that points at PyTorch's memory and keeps the tensor alive. A 2-D tensor
becomes a multi-component array:

```python
>>> vec = dlpack_to_vtk(torch.rand(4, 3, dtype=torch.float64))
>>> vec.shape, vec.dtype, vec.class_name
((4, 3), dtype('float64'), 'vtkTypeFloat64Array')
```

## A round trip

Let's compute something in PyTorch and hand it to a VTK filter:

```python
>>> from vtkmodules import vtkFiltersCore as filters_core
>>> w = imaging_core.vtkRTAnalyticSource()()
>>> t = torch.from_dlpack(DLPackArray(w.point_data['RTData']))
>>> z = (t - t.mean()) / t.std()
>>> w.point_data['zscore'] = dlpack_to_vtk(z[:, 0].contiguous())
>>> w.point_data['zscore'].range
(-2.6403186321258545, 2.819831371307373)
>>> iso = filters_core.vtkContourFilter(input_array='zscore', contour_values=[0])(w)
>>> iso.number_of_points
2954
>>> iso.point_data['zscore'].range
(0.0, 0.0)
```

The z-score is a toy, but the pattern isn't: run a model, or any GPU
computation, in PyTorch and give the result straight to VTK. (Note the
`.contiguous()`. More on that below.)

## JAX and CuPy

Nothing here is specific to PyTorch. JAX works the same way:

```python
>>> import jax.numpy as jnp
>>> j = jnp.from_dlpack(DLPackArray(w.point_data['RTData']))
>>> j.shape, j.dtype
((9261, 1), dtype('float32'))
>>> dlpack_to_vtk(jnp.arange(4.0))
VTKAOSArray(shape=(4,), dtype=float32)
```

So does CuPy, and this is where it gets interesting, because CuPy's memory
lives on an NVIDIA GPU. With VTK built with Viskores (`VTK_ENABLE_VISKORES`),
`dlpack_to_vtk()` wraps device memory in a `vtkmDataArray` without copying it
to the host, and Viskores-accelerated filters can work on it where it is:

```python
import cupy
from vtkmodules.util.dlpack_support import DLPackArray, dlpack_to_vtk

gpu = cupy.arange(1_000_000, dtype=cupy.float32)
arr = dlpack_to_vtk(gpu)                          # stays on the GPU
back = cupy.from_dlpack(DLPackArray(arr))         # and back, still no copy
```

TODO(Berk): run this on a CUDA machine with a Viskores-enabled build and
replace it with a REPL session and real output. I can only run the host side
on my Mac. Without Viskores, importing a device tensor raises `RuntimeError`
instead of quietly copying it to the host.

## The fine print

DLPack describes one block of memory, so some VTK arrays can't take part:

```python
>>> import numpy as np
>>> from vtkmodules import vtkCommonCore as common_core
>>> xs = np.arange(3, dtype=np.float32)
>>> soa = common_core.vtkSOADataArrayTemplate[np.float32]([xs, xs, xs])
>>> from vtkmodules.util.dlpack_support import vtk_to_dlpack
>>> vtk_to_dlpack(soa)
Traceback (most recent call last):
...
ValueError: DLPack describes one contiguous buffer, but this array reports 3 (an SoA layout). Convert it to AoS first, or export each component separately.
```

Implicit arrays are refused too, since they have no memory at all. Going the
other way, a tensor has to be at most 2-D and contiguous:

```python
>>> dlpack_to_vtk(torch.zeros(4, 3).t())
Traceback (most recent call last):
...
ValueError: only C-contiguous tensors can be wrapped without copying; strides (1, 3) != (4, 1). Make the source contiguous first.
```

That's why the round trip needed `.contiguous()`: `z[:, 0]` is a strided
column. In every case, VTK refuses rather than silently copying. I think
that's the right call for an interface whose whole point is not copying.

And a few things DLPack itself can't carry, which you should know before you
rely on this for GPU memory:

* **Streams.** A consumer can ask the producer to make the data safe to read on
  its stream. VTK ignores that request. If something asynchronous produced
  the data, synchronize before exporting.
* **Device ordinal.** `DLPackArray(array, device_id=...)` reports whatever you
  pass. On a multi-GPU machine, pass the right one.
* **Intel GPUs.** A Level Zero pointer only means something inside the context
  that allocated it, and DLPack has nowhere to put a context. VTK refuses
  those rather than guessing.
* **Old numpy.** Before numpy 2.1, `numpy.from_dlpack()` marks every import
  read-only.
* **Apple GPUs.** A Metal tensor's data pointer is the Metal buffer object,
  not memory the CPU can read, so VTK refuses Metal tensors. Call `.cpu()`
  first.

TODO(Berk): next-post teaser, once this is back in the schedule.

TODO(Berk): thanks.
