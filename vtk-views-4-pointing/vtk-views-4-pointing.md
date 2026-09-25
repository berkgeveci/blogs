# Pointing at Things

Up to now in this series, the scene has been something to look at: shapes,
colors, volumes and annotations. This blog is about pointing at it. There are
two ways: selecting part of the data, for example what's inside a rectangle
the user drags, and widgets, the handles, planes and boxes the user drags
around the scene to set something.

## Selecting

What a region of the screen means is up to the view's selector. Here are a
sphere and a cone, and a selection of what's in the left half of the window:

```python
>>> from vtkmodules.vtkCommonCore import vtkCommand
>>> from vtkmodules.vtkFiltersSources import vtkConeSource, vtkSphereSource
>>> from vtkmodules.vtkViewsScivis import vtkScivisView
>>> import vtkmodules.vtkRenderingOpenGL2
>>> view = vtkScivisView(size=(800, 600))
>>> ball = view.show(vtkSphereSource(center=(-1.5, 0, 0), theta_resolution=32, phi_resolution=32),
...                  color='steel_blue')
>>> cone = view.show(vtkConeSource(center=(1.5, 0, 0), resolution=32), color='gold')
>>> view.ResetCamera()
>>> view.Render()
>>> width, height = view.size
>>> view.selector.SelectCells()
>>> view.selector.SelectRegion(0, 0, width // 2, height)
>>> ball.current_selection, cone.current_selection
(vtkSelection(content_type='INDICES', field_type='CELL', 911 values), vtkSelection(0 nodes))
```

<!-- snapshot view=selected.png -->

![The selected cells](images/selected.png)

A few things to note:

* Each representation has a selection of its own. The sphere has the 911
  cells of it that can be seen in that half of the window, and the cone's is
  empty, since none of it is there.
* A selection is a `vtkSelection`, with everything from my
  [selections blog](../vtk-selections/vtk-selections.md): it can be combined
  with others, converted and extracted.
* The view draws what's selected, highlighted, without being asked.

In an application, the user drags the rectangle. `view.interaction_mode =
'selection'` makes a mouse drag select instead of rotating the camera, and the
selector tells you when the selection changes:

```python
>>> picked = []
>>> observer = view.selector.AddObserver(vtkCommand.SelectionChangedEvent,
...                                      lambda caller, event: picked.append(event))
>>> view.selector.SelectRegion(0, 0, width, height // 2)
>>> len(picked)
1
```

TODO(Berk): the plain `Examples/Views/Scivis/selection.py` observes the view
instead of the selector, and the view never fires this event, so the example
never reports anything (bug, in the Views Scivis todo). Maybe the view should
forward the event, since that's what people will try first.

There are two ways to read a region. The default, `'surface'`, selects what
can be seen in it, as above. `'frustum'` selects everything inside the region
extended into the scene, seen or not:

```python
>>> view.selector.mode = 'frustum'
>>> view.selector.SelectRegion(0, 0, width // 2, height)
>>> ball.current_selection
vtkSelection(content_type='FRUSTUM', field_type='CELL', 8 values)
```

A frustum selection is a query rather than a list of ids: its 8 values are the
corners of the frustum. Extract it (as in the selections blog) to get the
cells.

## Widgets

A widget is something the user drags in the scene to set a value: a ruler to
measure with, a plane to cut with, a box to crop to. The view makes them and
places them over the scene, and takes a function to call when one is moved.
Let's clip the wavelet with a plane the user can move:

```python
>>> from vtkmodules.vtkCommonDataModel import vtkPlane
>>> from vtkmodules.vtkFiltersGeneral import vtkClipDataSet
>>> from vtkmodules.vtkImagingCore import vtkRTAnalyticSource
>>> view2 = vtkScivisView(size=(800, 600))
>>> cut = vtkPlane(normal=(1, 0, 0))
>>> clipped = view2.show(vtkRTAnalyticSource() >> vtkClipDataSet(clip_function=cut))
>>> clipped.ColorByPointArray('RTData')
>>> view2.ViewIsometric()
>>> def follow(plane):
...     cut.origin, cut.normal = plane.origin, plane.normal
>>> plane = view2.widgets.AddPlane(callback=follow)
>>> len(view2.widgets)
1
```

When the user drags the plane, `follow()` is called with its new position,
and it moves the plane the clip filter cuts with. Here, let's move the widget
from code and tell it it was dragged, which is all a mouse drag does:

```python
>>> plane.representation.normal = (1, 1, 0)
>>> plane.InvokeEvent(vtkCommand.InteractionEvent)
0
>>> tuple(round(n, 3) for n in cut.normal)
(0.707, 0.707, 0.0)
```

(The `0` is what `InvokeEvent()` returns: nothing aborted the event.)

<!-- snapshot view2=clipped.png -->

![The wavelet, clipped by a plane widget](images/clipped.png)

`callback` is called while the user drags, and `end_callback` when they let
go, for anything too slow to do continuously. Each kind of widget hands over
the value it stands for: a ruler (`AddDistance()`) gives a distance, a plane
a `vtkPlane`, a box (`AddBox()`) a transform, a line its two ends, and so on.
Reading goes through the widget too: `plane.normal` is the representation's
normal.

TODO(Berk): assigning doesn't: `plane.normal = (1, 1, 0)` quietly makes a
Python attribute on the widget, and the plane doesn't move (bug in the
pythonic widgets, in the array TODOs). Hence `plane.representation.normal`
above; switch to `plane.normal` once assignments forward.

TODO(Berk): widgets placed over the scene come out at half its size (VTK's
default place factor of 0.5; bug in the Views Scivis todo). Here that puts the
whole widget inside the data, so the picture shows the clip but not the plane
that made it. Regenerate the picture once placement is fixed.

TODO(Berk): widgets are on the views-scivis-widgets branch and per
representation selection on views-scivis-selection-ownership, both unpushed.

In my last blog in this series, I will put a view in an application, with a
user interface around it.

TODO(Berk): thanks.
