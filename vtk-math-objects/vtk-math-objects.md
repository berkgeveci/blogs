# Math Objects That Behave Like Math

This series has been about arrays and the datasets they live in. But VTK also
has small math objects: vectors, colors, matrices and implicit functions. In
C++, most of them have always had operators. In Python, you used to spell
everything out: `GetElement(i, j)` for a matrix entry, `Multiply4x4()` for a
product, `AddFunction()` and `SetOperationTypeToDifference()` to combine two
shapes. Now they behave like the math they represent.

TODO(Berk): everything in this blog is on master, not in 9.7.x. The tuple
operators, the matrix API and the implicit function API were merged to master
July 2-4, 2026, a week after 9.7 branched (rc0, June 25), and weren't
backported. Say which release they arrive in, and that the nightly wheels have
them.

## Vectors and colors

`vtkVector`, `vtkColor` and `vtkQuaternion` are small fixed-size tuples. In
C++, they have always had arithmetic. In Python, they now do too:

```python
>>> import numpy as np
>>> from vtkmodules import vtkCommonDataModel as data_model
>>> from vtkmodules import vtkCommonMath as common_math
>>> v = data_model.vtkVector3d(1, 2, 3)
>>> u = data_model.vtkVector3d(4, 5, 6)
>>> v + u, 2 * v, v.Dot(u), v.Cross(u)
(vtkVector3d(5.0, 7.0, 9.0), vtkVector3d(2.0, 4.0, 6.0), 32.0, vtkVector3d(-3.0, 6.0, -3.0))
>>> np.array(v)
array([1., 2., 3.])
>>> orange = data_model.vtkColor3d(1, 0.5, 0)
>>> blue = data_model.vtkColor3d(0, 0, 1)
>>> (orange + blue) * 0.5
vtkColor3d(0.5, 0.25, 0.5)
>>> data_model.vtkColor3ub(255, 128, 0).ToDouble()
vtkColor3d(1.0, 0.5019607843137255, 0.0)
```

In VTK 9.7, `v + u` raises a `TypeError`, and `v` prints as
`vtkmodules.vtkCommonDataModel.vtkVector3d([1.0, 2.0, 3.0])`.

## Matrices

`vtkMatrix4x4` and `vtkMatrix3x3` get numpy-style indexing and operators.
Here is a rotation by 90 degrees about z, followed by a translation:

```python
>>> m = common_math.vtkMatrix4x4([[0, -1, 0, 1],
...                               [1,  0, 0, 2],
...                               [0,  0, 1, 3],
...                               [0,  0, 0, 1]])
>>> m[0, 3], m[:3, 3]
(1.0, array([1., 2., 3.]))
>>> ~m
vtkMatrix4x4([[0.0, 1.0, 0.0, -2.0], [-1.0, 0.0, -0.0, 1.0], [0.0, -0.0, 1.0, -3.0], [-0.0, 0.0, -0.0, 1.0]])
>>> m @ ~m == common_math.vtkMatrix4x4()
True
>>> np.asarray(m)[:3, :3]
array([[ 0., -1.,  0.],
       [ 1.,  0.,  0.],
       [ 0.,  0.,  1.]])
```

A few things to note:

* A matrix takes nested lists (or a flat list of 16 numbers), and indexing
  works like numpy's: a single entry is a float, and anything bigger, like the
  translation column `m[:3, 3]`, is a numpy array. Assigning works the same
  way, as in `m[:3, 3] = (4, 5, 6)`.
* `~` inverts and `@` multiplies, and `==` compares entries (a new matrix is
  the identity).
* `np.asarray(m)` gives the whole matrix to numpy.

Anything in VTK that hands out a matrix hands out one of these, such as a
transform's `matrix` property, so you can compose, invert and inspect
transforms without a single `GetElement()`.

TODO(Berk): two gaps. `m @ (1, 0, 0, 1)` raises `TypeError` (you need
`m.MultiplyPoint()`), and `~m` of a singular matrix silently returns the
identity. Both in the array TODOs; fix before posting?

## Implicit functions

An implicit function is a function of space whose sign says which side of a
shape you are on: negative inside, positive outside. VTK uses them to cut,
clip and select data, and to model shapes. They now combine with Python's set
operators. Here is a ball, trimmed by a box, with a hole drilled through it:

```python
>>> ball = data_model.vtkSphere(radius=1.0)
>>> box = data_model.vtkBox(bounds=(-0.8, 0.8, -0.8, 0.8, -0.8, 0.8))
>>> hole = data_model.vtkCylinder(radius=0.4, axis=(0, 0, 1))
>>> shape = (ball & box) - hole
>>> shape
vtkImplicitBoolean(operation='Difference', functions=2)
>>> shape(0, 0, 0), shape(0.6, 0, 0)
(0.16000000000000003, -0.19999999999999996)
```

`|` is union, `&` is intersection, `-` is difference and `~` turns a shape
inside out, so `ball - hole` and `ball & ~hole` are the same shape. The
center is in the hole, so it's outside the shape (positive). A point at 0.6
along x is inside.

Calling a function with 3 numbers gives one value. Calling it with an N x 3
array gives N values, computed in C++. That makes a Monte Carlo estimate of
the shape's volume a one-liner:

```python
>>> points = np.random.default_rng(0).uniform(-1, 1, (2_000_000, 3))
>>> float((shape(points) <= 0).mean() * 8)
2.685056
```

Any array of points works, including a dataset's. Let's sample the shape on
an image and pull out its surface:

```python
>>> from vtkmodules import vtkFiltersCore as filters_core
>>> from vtkmodules.util import functions
>>> img = data_model.vtkImageData(dimensions=(61, 61, 61), spacing=(0.04, 0.04, 0.04),
...                               origin=(-1.2, -1.2, -1.2))
>>> img.point_data['shape'] = shape(img.points.data)
>>> surface = filters_core.vtkContourFilter(input_array='shape', contour_values=[0])(img)
>>> surface.number_of_cells, float(functions.area(surface).sum())
(23860, 14.74103306628956)
```

The image's points are implicit (see my
[implicit arrays blog](https://www.kitware.com/arrays-that-arent-there/)), so
this computes 226,981 coordinates on the fly and evaluates the shape at each
of them, in a few milliseconds.

And a shape can go anywhere VTK takes an implicit function. Here is the same
shape, 10 times bigger, selecting cells from the wavelet:

```python
>>> from vtkmodules import vtkFiltersExtraction as filters_extraction
>>> from vtkmodules import vtkImagingCore as imaging_core
>>> big = (data_model.vtkSphere(radius=10)
...        & data_model.vtkBox(bounds=(-8, 8, -8, 8, -8, 8))) - data_model.vtkCylinder(radius=4, axis=(0, 0, 1))
>>> w = imaging_core.vtkRTAnalyticSource()()
>>> inside = filters_extraction.vtkExtractGeometry(implicit_function=big)(w)
>>> inside.number_of_cells, w.number_of_cells
(1536, 8000)
```

TODO(Berk): `functions.area()` crashes (segfault) on an empty dataset, such
as a contour that found nothing. It's a C++ bug in `vtkCellQuality` from 9.7,
in the array TODOs; a backport candidate.

TODO(Berk): thanks. The tuple operators, matrix and implicit function layers
are all yours (2026).

TODO(Berk): next-post teaser.
