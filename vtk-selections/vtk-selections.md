# Selections Are Sets

If you use ParaView, you have used selections: the points you picked with the
mouse, the cells that Find Data found. In VTK, a selection (`vtkSelection`)
is a description of what to select, and `vtkExtractSelection` applies it to
data. The description can be a list of ids, but it can also be a query:
cells whose temperature is above a threshold, points near a location, blocks
of a composite dataset. Selections were always powerful and never pleasant to
build in Python, with a `vtkSelectionNode`, content and field type
constants, and an information object for anything extra. Now they are
one-liners, and they combine like Python sets.

## A query

Let's select the hot points of the wavelet, the ones with `RTData` between
250 and 300:

```python
>>> import numpy as np
>>> from vtkmodules import vtkCommonDataModel as data_model
>>> from vtkmodules import vtkFiltersExtraction as filters_extraction
>>> from vtkmodules import vtkImagingCore as imaging_core
>>> hot = data_model.vtkSelection().from_thresholds('RTData', (250, 300), field_type='POINT')
>>> hot
vtkSelection(content_type='THRESHOLDS', field_type='POINT', 1 values)
>>> source = imaging_core.vtkRTAnalyticSource()
>>> extract = filters_extraction.vtkExtractSelection()
>>> extract.SetInputData(1, hot)
>>> pipeline = source >> extract
>>> pipeline().number_of_points
112
```

The selection goes into the second input of `vtkExtractSelection`, and the
data into the first. The result is an unstructured grid with the 112 hot
points (and a `vtkOriginalPointIds` array to map them back). numpy agrees:

```python
>>> rtdata = np.asarray(source().point_data['RTData'])
>>> int(((rtdata >= 250) & (rtdata <= 300)).sum())
112
```

TODO(Berk): the `np.asarray` is there because VTK arrays don't support `&`
(or `|`, `^`, `~`) today, and comparisons return int8, so masks index wrong.
Both are in the array TODOs; drop the `np.asarray` once they're fixed.

## Set algebra

Selections combine with Python's set operators: `|` for union, `&` for
intersection, `^` for symmetric difference and `~` for complement.

```python
>>> cold = data_model.vtkSelection().from_thresholds('RTData', (0, 80), field_type='POINT')
>>> def count(selection):
...     extract.SetInputData(1, selection)
...     return pipeline().number_of_points
>>> count(cold), count(hot | cold), count(hot & cold), count(~(hot | cold))
(345, 457, 0, 8804)
>>> hot | cold
vtkSelection(2 nodes, expression='(A) | (B)')
```

Hot or cold is 112 + 345 points, hot and cold is nothing, and neither is the
remaining 8804 of the 9261. Under the covers, a combined selection is a set
of nodes plus an expression string, which is how `vtkSelection` has
combined nodes since 2018. The operators write the expression for you.

## Queries, not lists

A mask or a list of ids is tied to the data it came from. A query isn't.
Here is the same `hot` selection applied as the source changes:

```python
>>> extract.SetInputData(1, hot)
>>> for xfreq in (60, 70, 80):
...     source.x_freq = xfreq
...     print(xfreq, pipeline().number_of_points)
60 112
70 121
80 126
```

The pipeline re-runs the query each time. When you do need ids, the
conversion is one call:

```python
>>> ids = filters_extraction.vtkConvertSelection.ToIndexSelection(hot, source())
>>> ids[0].content_type, ids[0].selection_list.GetNumberOfTuples()
('INDICES', 126)
```

## Qualifiers

Selection nodes take qualifiers as keywords. For example, `containing_cells`
turns a point selection into the cells that use those points:

```python
>>> source.x_freq = 60
>>> hot_cells = data_model.vtkSelection().from_thresholds(
...     'RTData', (250, 300), field_type='POINT', containing_cells=1)
>>> count(hot_cells), extract.GetOutput().number_of_cells
(578, 312)
```

The 312 cells that touch a hot point, with their 578 points.

## Blocks

For composite datasets, blocks can be selected too, and combined with the
other kinds. Here are three wavelets with different frequencies in a
multiblock dataset:

```python
>>> blocks = data_model.vtkMultiBlockDataSet()
>>> for i, xfreq in enumerate((60, 70, 80)):
...     source.x_freq = xfreq
...     blocks.SetBlock(i, source())
>>> last = data_model.vtkSelection().from_blocks([3])
>>> last[0].field_type = 'POINT'
>>> extract.SetInputData(1, last & hot)
>>> result = extract(blocks)
>>> [ds.number_of_points for ds in result]
[126]
```

TODO(Berk): `from_blocks()` doesn't set a field type, and without one the
extraction selects nothing (with a misleading "inconsistent field types"
error), hence the `last[0].field_type` line. Fix before posting? Also, block
indices are flat: 0 is the multiblock itself, so the third block is 3.

TODO(Berk): everything here is master-only (the selection API was merged
July 3, 2026, after 9.7 branched); say which release.

TODO(Berk): thanks. The selection API is yours (2026); Utkarsh Ayachit added
selection expressions to `vtkSelection` (2018). Next-post teaser.
