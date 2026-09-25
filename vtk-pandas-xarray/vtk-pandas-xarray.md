# VTK Meets pandas and xarray

Most people who analyze data in Python never touch VTK. They have pandas for
tables and xarray for labeled, gridded data, often climate and weather data in
netCDF or Zarr. In
[Bridging Data and Visualization](https://www.kitware.com/bridging-data-and-visualization-interactive-scientific-exploration-with-vtk-xarray-interoperability/),
Dan Lipsa and colleagues showed how to open an xarray dataset in VTK and
ParaView. In this blog, I will pick up where their three-line snippet left
off: what the data looks like once it's in VTK, what the mesh adds, and how to
get arrays back out to pandas.

## From xarray to VTK

Let's use one of xarray's tutorial datasets: two years of air temperature
over North America, four times a day, on a 2.5 degree grid.

```python
>>> import numpy as np
>>> import pandas as pd
>>> import xarray as xr
>>> from vtkmodules.util import xarray_support
>>> from vtkmodules.util import functions
>>> ds = xr.tutorial.open_dataset('air_temperature')
>>> ds.air.dims, ds.air.shape
(('time', 'lat', 'lon'), (2920, 25, 53))
>>> reader = ds.vtk.create_reader()
>>> air = reader()
>>> air.GetClassName(), air.number_of_points, air.number_of_cells
('vtkStructuredGrid', 1404, 1325)
>>> np.array_equal(air.cell_data['air'], ds.air.isel(time=0).values.ravel())
True
```

A few things to note:

* Importing `xarray_support` adds the `vtk` accessor to xarray datasets, and
  `create_reader()` returns a VTK reader that reads from the dataset rather
  than from a file. Calling it runs it, as with any VTK algorithm.
* The reader follows the CF conventions. The temperatures are values for
  25 x 53 grid cells, and the latitudes and longitudes are the cells' centers,
  so VTK makes 1325 cells with 26 x 54 points at their corners.
* Since `lat` and `lon` are in degrees north and east, those points are on a
  sphere of radius 1. (`reader.SphericalCoordinatesOff()` gives a flat
  rectilinear grid in degrees instead.)
* Only the first time step is in `air`. More on time below.

## What the mesh adds

Here's a question with a classic trap: what's the average temperature in this
region?

```python
>>> t = air.cell_data['air']
>>> area = functions.area(air)
>>> float(t.mean()), float((area * t).sum() / area.sum())
(274.1662716981132, 279.7671300985986)
```

The two answers differ by more than 5 degrees. Cells shrink toward the pole,
so a plain mean gives the cold north too much weight. The second answer
weighs each cell by its area, which VTK knows because it has the mesh. xarray
users usually weigh by the cosine of the latitude instead:

```python
>>> float(ds.air.isel(time=0).weighted(np.cos(np.deg2rad(ds.lat))).mean())
279.7662434436139
```

They agree to a thousandth of a degree. Both are approximations of the exact
cell areas; VTK's cells are flat, and the cosine is taken at the cell centers.
The point isn't that VTK is better at averages. It's that the mesh carries
this knowledge, so the same `area` also works on a grid that isn't a regular
lat/lon grid, where there is no simple cosine rule.

## Time

The reader lists the dataset's times, and a time request updates `air` in
place:

```python
>>> from vtkmodules.vtkCommonExecutionModel import vtkStreamingDemandDrivenPipeline as sddp
>>> times = reader.GetOutputInformation(0).Get(sddp.TIME_STEPS())
>>> len(times), np.datetime64(int(times[4]), 'ns')
(2920, np.datetime64('2013-01-02T00:00:00.000000000'))
>>> def air_at(time):
...     reader.UpdateTimeStep(time)
...     return reader.GetOutputDataObject(0)
>>> def mean_air(time):
...     return float((area * air_at(time).cell_data['air']).sum() / area.sum())
>>> series = pd.Series([mean_air(time) for time in times], index=ds.time.values)
>>> monthly = series.resample('MS').mean()
>>> monthly.idxmin(), monthly.idxmax()
(Timestamp('2014-02-01 00:00:00'), Timestamp('2014-08-01 00:00:00'))
```

The times are nanoseconds since 1970, which is how numpy stores
`datetime64`. That's 2920 time steps, each read and averaged on the sphere by
VTK, in a few seconds. Once the answers are in a pandas series, pandas does
what it's good at: the coldest month in these two years was February 2014,
and the warmest was August 2014.

## Back to pandas

Arrays go the other way too. `to_pandas()` turns a dataset's point, cell or
field data into a data frame, with a column per array (and a column per
component for vectors):

```python
>>> air = air_at(times[0])
>>> air.cell_data['area'] = area
>>> df = air.cell_data.to_pandas()
>>> df.head(3)
     air      area
0  241.2  0.000492
1  242.5  0.000492
2  243.5  0.000492
>>> float(df.area[df.air < 273.15].sum() / df.area.sum())
0.30437737537514603
```

So at 00:00 UTC on January 1, 2013, 30% of the region was below freezing,
by area.

And `from_pandas()` takes a data frame back, replacing the arrays:

```python
>>> df['celsius'] = df.air - 273.15
>>> air.cell_data.from_pandas(df)
>>> air.cell_data.keys()
('air', 'area', 'celsius')
```

TODO(Berk): `to_xarray()` exists too, but it makes a flat Dataset with one
`index` dimension; it doesn't know the grid's dimensions or coordinates. Show
it, or improve it first (dims and coords for image, rectilinear and structured
data)?

TODO(Berk): the reader loads every time step when asked for time index 0
(and on its first update), in the array TODOs. Fix before claiming "one step
at a time" loudly.

TODO(Berk): thanks. Dan Lipsa wrote the xarray reader; `to_pandas()` /
`to_xarray()` history.

TODO(Berk): next-post teaser.
