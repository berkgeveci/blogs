# Color That Means Something

In my [last blog](../vtk-views-1-a-view/vtk-views-1-a-view.md), I put shapes
in a view and colored them by name. Scientific visualization mostly colors
by data instead, and a color only means something if something explains it:
a scalar bar. In plain VTK, that's a lookup table per mapper, a scalar bar
actor per array, and keeping them all in agreement yourself. A view does that
bookkeeping.

## Coloring by an array

Let's make two spheres of different sizes, measured against the same
elevation scale, and color both by it:

```python
>>> from vtkmodules.vtkCommonCore import vtkLookupTable
>>> from vtkmodules.vtkFiltersCore import vtkElevationFilter
>>> from vtkmodules.vtkFiltersSources import vtkSphereSource
>>> from vtkmodules.vtkViewsScivis import vtkScivisView
>>> import vtkmodules.vtkRenderingOpenGL2
>>> view = vtkScivisView(size=(800, 500))
>>> spheres = []
>>> for center, radius in [((-3, 0, 0), 1.0), ((3, 0, 0), 2.5)]:
...     sphere = vtkSphereSource(center=center, radius=radius,
...                              theta_resolution=48, phi_resolution=48)
...     elevation = vtkElevationFilter(low_point=(0, -2.5, 0), high_point=(0, 2.5, 0))
...     rep = view.show(sphere >> elevation)
...     rep.ColorByPointArray('Elevation')
...     spheres.append(rep)
>>> view.ResetCamera()
>>> view.Render()
>>> len(view.scalar_bars), [bar.title for bar in view.scalar_bars]
(1, ['Elevation'])
```

A few things to note:

* We never asked for a scalar bar. Coloring by an array is enough: the view
  keeps one bar for each array its representations are drawing, and retires
  it when nothing draws that array anymore.
* There is one bar, not two. A scalar bar describes the scene rather than
  any one representation, so two representations drawing "Elevation" share a
  bar, and the bar spans both of their ranges. The small sphere only covers
  the middle of it.
* They also share a lookup table, so the same elevation is the same color
  on both spheres.

![Two spheres, one scale](images/elevation.png)

The bars are a container, by array name:

```python
>>> 'Elevation' in view.scalar_bars
True
>>> low, high = view.scalar_bars['Elevation'].lookup_table.range
>>> round(low, 2), round(high, 2)
(0.0, 1.0)
```

## Choosing the colors

The lookup tables come from the view's lookup table manager, which maps array
names to tables. To choose the colors of an array, register a table there:

```python
>>> view2 = vtkScivisView(size=(800, 500))
>>> for center, radius in [((-3, 0, 0), 1.0), ((3, 0, 0), 2.5)]:
...     sphere = vtkSphereSource(center=center, radius=radius,
...                              theta_resolution=48, phi_resolution=48)
...     elevation = vtkElevationFilter(low_point=(0, -2.5, 0), high_point=(0, 2.5, 0))
...     rep = view2.show(sphere >> elevation, interpolate_scalars_before_mapping=True)
...     rep.ColorByPointArray('Elevation')
>>> table = vtkLookupTable(number_of_table_values=8, hue_range=(0.667, 0.0),
...                        range=(0.25, 0.75))
>>> table.Build()
>>> view2.lookup_table_manager['Elevation'] = table
>>> view2.ResetCamera()
>>> view2.Render()
>>> view2.scalar_bars['Elevation'].lookup_table is table, table.range
(True, (0.25, 0.75))
```

With only eight colors, `interpolate_scalars_before_mapping` keeps the bands
sharp: the elevations are interpolated across each triangle and mapped to
colors afterwards, rather than the other way around.

TODO(Berk): ParaView turns this on by default, and the view doesn't; the
bands come out jagged without it. Suggested as the default in the Views Scivis
todo; drop the keyword here if that happens.

A table you register keeps the range you gave it. One the view makes for you
is spanned over the data, as above. The manager is also the only place to set
a table: setting one on a representation (`rep.color_map = table`) doesn't
stick, because the view offers the array's shared table again on every
render. That's what keeps the representations in agreement.

TODO(Berk): registering a table *after* the array was first drawn doesn't
keep its range today: the view goes on spanning it over the data (bug, in the
Views Scivis todo). That's the interactive case, a user picking a map after
seeing the data, so fix before posting.

How the bars look belongs to the set of bars, not to a bar, since bars come
and go as representations do:

```python
>>> view2.scalar_bars.label_font_size = 14
>>> view2.scalar_bars.title_font_size = 18
>>> view2.scalar_bars.draggable = True
```

`draggable` lets the user move a bar with the mouse, and a bar that has been
moved stays where it was put.

![Eight colors, a fixed range](images/table.png)

## Blocks

Composite datasets are colored block by block. Here are three shapes in one
multiblock dataset, shown as one representation:

```python
>>> from vtkmodules.vtkCommonDataModel import vtkMultiBlockDataSet
>>> from vtkmodules.vtkFiltersSources import vtkConeSource, vtkCylinderSource
>>> shapes = vtkMultiBlockDataSet()
>>> for i, source in enumerate([
...         vtkSphereSource(center=(-3, 0, 0), theta_resolution=32, phi_resolution=32),
...         vtkConeSource(resolution=32),
...         vtkCylinderSource(center=(3, 0, 0), resolution=32)]):
...     shapes.SetBlock(i, source())
>>> view3 = vtkScivisView(size=(800, 500))
>>> rep = view3.show(shapes)
>>> rep.blocks[1].color = 'tomato'
>>> rep.blocks[3].visibility = False
>>> rep.blocks[1].color, rep.blocks[2].color
((1.0, 0.3882, 0.2784), (1.0, 1.0, 1.0))
>>> view3.ResetCamera()
```

`rep.blocks` takes the block's flat index, where 0 is the multiblock dataset
itself, so the sphere is 1 and the cylinder is 3. A block you haven't touched
reports what it's drawn with.

TODO(Berk): don't loop over `rep.blocks` today: it has no length, and any index
works, so `for b in rep.blocks` never ends (bug, in the Views Scivis todo).

![Blocks](images/blocks.png)

In my next blog, I will look at data a surface can't show, with volumes, and
at things with no data behind them at all: text and axes.

TODO(Berk): thanks.
