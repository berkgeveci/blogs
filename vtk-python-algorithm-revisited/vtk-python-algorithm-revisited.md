# vtkPythonAlgorithm, Twelve Years Later

In 2014, I wrote about [vtkPythonAlgorithm](../vtk-python-algorithm/vtk-python-algorithm.md),
which lets you write real VTK algorithms in Python, and then used it to build
[an HDF5 reader with h5py](../h5py-reader/h5py-reader.md). A whole series on
the pipeline followed, all built on `VTKPythonAlgorithmBase`. That class has
barely changed since. Everything around it has: the arrays, the datasets, the
pipeline syntax and, more recently, the pipeline's own metadata, which now
behaves like a Python dictionary. So let's build that reader again.

## Some files to read

As in 2014, let's write a series of HDF5 files from the wavelet, changing its
x frequency from file to file:

```python
>>> import h5py
>>> from vtkmodules import vtkCommonDataModel as data_model
>>> from vtkmodules import vtkFiltersCore as filters_core
>>> from vtkmodules import vtkImagingCore as imaging_core
>>> from vtkmodules.util.vtkAlgorithm import VTKPythonAlgorithmBase
>>> w = imaging_core.vtkRTAnalyticSource()
>>> for i, xfreq in enumerate(range(60, 70)):
...     w.x_freq = xfreq
...     img = w()
...     with h5py.File(f'data{i}.h5', 'w') as f:
...         f['RTData'] = img.point_data['RTData'].reshape(img.dimensions[::-1])
>>> h5py.File('data0.h5')['RTData'].shape
(21, 21, 21)
```

HDF5 (like numpy) is C order, and VTK's points go i first, so the array is
stored as `[k, j, i]`, with the dimensions reversed (see my
[datasets blog](../vtk-datasets-in-python/vtk-datasets-in-python.md)).

## The reader

Here is the whole reader. It reports the extent of the data and the time
steps (one per file), and reads only the part of a file that it's asked for:

```python
>>> class HDF5Source(VTKPythonAlgorithmBase):
...     def __init__(self, file_names=()):
...         super().__init__(nInputPorts=0, nOutputPorts=1, outputType='vtkImageData')
...         self.file_names = list(file_names)
...
...     def RequestInformation(self, request, inInfo, outInfo):
...         with h5py.File(self.file_names[0]) as f:
...             nk, nj, ni = f['RTData'].shape
...         info = outInfo[0]
...         info['WHOLE_EXTENT'] = (0, ni - 1, 0, nj - 1, 0, nk - 1)
...         info['TIME_STEPS'] = range(len(self.file_names))
...         info['TIME_RANGE'] = (0, len(self.file_names) - 1)
...         info['CAN_PRODUCE_SUB_EXTENT'] = 1
...         return 1
...
...     def RequestData(self, request, inInfo, outInfo):
...         info = outInfo[0]
...         step = round(info.get('UPDATE_TIME_STEP', 0))
...         i0, i1, j0, j1, k0, k1 = info['UPDATE_EXTENT']
...         with h5py.File(self.file_names[step]) as f:
...             data = f['RTData'][k0:k1 + 1, j0:j1 + 1, i0:i1 + 1]
...         output = data_model.vtkImageData.GetData(info)
...         output.extent = (i0, i1, j0, j1, k0, k1)
...         output.point_data['RTData'] = data.ravel()
...         return 1
```

Compare this with the 2014 version:

* `outInfo` is a `vtkInformationVector`, one entry per output port, and it
  now acts like a list: `outInfo[0]` instead of
  `outInfo.GetInformationObject(0)`.
* That entry is a `vtkInformation`, and it now acts like a dictionary. Keys
  can be given by name, so `info['WHOLE_EXTENT'] = ...` replaces
  `info.Set(vtk.vtkStreamingDemandDrivenPipeline.WHOLE_EXTENT(), ..., 6)`,
  and `info.get()` takes a default for keys that may not be there.
* The output is a regular dataset, with `extent` and `point_data`. No
  `dataset_adapter`, no `SetActiveScalars()`.
* One more key: `CAN_PRODUCE_SUB_EXTENT` tells the pipeline that the reader
  can read part of its data. The 2014 reader didn't set it (my
  [streaming blog](../streaming-time/streaming-time.md) did). Without it, the
  pipeline won't ask the reader for part of the data, so the hyperslab code
  never gets to do its job.

## Using it

A Python algorithm is a VTK algorithm, so the rest of the new syntax works
too. Calling it runs it:

```python
>>> reader = HDF5Source([f'data{i}.h5' for i in range(10)])
>>> img = reader()
>>> img.dimensions, img.point_data['RTData'].range
((21, 21, 21), (37.35310363769531, 276.8288269042969))
```

And `>>` connects it to other algorithms:

```python
>>> contour = filters_core.vtkContourFilter(input_array='RTData', contour_values=[200])
>>> pipeline = reader >> contour
>>> pipeline().number_of_cells
3124
```

## Filters

Filters work the same way, with an input port. Here is one that adds a copy
of an array scaled to the range 0 to 1, with the array's name as a
parameter:

```python
>>> class Normalize(VTKPythonAlgorithmBase):
...     def __init__(self, array_name='RTData'):
...         super().__init__(inputType='vtkImageData', outputType='vtkImageData')
...         self._array_name = array_name
...
...     @property
...     def array_name(self):
...         return self._array_name
...
...     @array_name.setter
...     def array_name(self, name):
...         self._array_name = name
...         self.Modified()
...
...     def RequestData(self, request, inInfo, outInfo):
...         inp = data_model.vtkImageData.GetData(inInfo[0])
...         out = data_model.vtkImageData.GetData(outInfo)
...         out.ShallowCopy(inp)
...         a = out.point_data[self.array_name]
...         out.point_data['normalized'] = (a - a.min()) / (a.max() - a.min())
...         return 1
>>> middle = filters_core.vtkContourFilter(input_array='normalized', contour_values=[0.5])
>>> (reader >> Normalize() >> middle)().number_of_cells
5480
```

`inInfo` is a list with one entry per input port, and each entry is a list of
that port's connections, so `inInfo[0]` is the first port. The parameter is a
Python property whose setter calls `Modified()`, so that the pipeline knows to
run the filter again when it changes.

## Time and pieces

Asking for a different time step, or for one piece of the data, goes through
the pipeline as in 2014 (the `1`s say the updates succeeded):

```python
>>> contour.UpdateTimeStep(5)
1
>>> contour.GetOutput().number_of_cells
2924
>>> contour.UpdatePiece(1, 2, 0)
1
>>> reader.GetOutputDataObject(0).extent
(0, 20, 0, 20, 9, 20)
```

Piece 1 of 2 is the upper half of the image in k, and that's all the reader
read from `data5.h5`, plus one layer of points that the contour filter asks
for so that the two halves meet.

## A dictionary of metadata

Since the pipeline's metadata is now a dictionary, it's also easy to look
at. Here is what our reader has been asked for, and what else is in there:

```python
>>> info = reader.GetOutputInformation(0)
>>> info['UPDATE_TIME_STEP'], info['UPDATE_PIECE_NUMBER'], info['UPDATE_NUMBER_OF_PIECES']
(5.0, 1, 2)
>>> info['TIME_STEPS']
(0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0)
>>> sorted(info.string_keys())
['ABORTED', 'CAN_PRODUCE_SUB_EXTENT', 'COMBINED_UPDATE_EXTENT', 'CONSUMERS', 'DATA_OBJECT', 'PREVIOUS_UPDATE_TIME_STEP', 'PRODUCER', 'TIME_RANGE', 'TIME_STEPS', 'UPDATE_EXTENT', 'UPDATE_NUMBER_OF_GHOST_LEVELS', 'UPDATE_NUMBER_OF_PIECES', 'UPDATE_PIECE_NUMBER', 'UPDATE_TIME_STEP', 'WHOLE_EXTENT']
```

The keys our reader set are there (`TIME_STEPS`, `WHOLE_EXTENT` and so on),
next to the requests that came from downstream and the executive's own
bookkeeping. When a pipeline doesn't do what you expect, this is the first
place to look.

TODO(Berk): the dictionary-style `vtkInformation` / `vtkInformationVector` API
is master-only, like the math objects (merged July 2, 2026, after 9.7
branched); say which release.
Also, a gotcha I hit while writing this: a new pipeline called with `()` after
`contour.UpdateTimeStep(5)` got time step 5 from the reader too (the time request
stays on the reader's output), which is why the filter section comes before the
time section. In the array TODOs with the `update(**kwargs)` item.

TODO(Berk): thanks, next-post teaser.
