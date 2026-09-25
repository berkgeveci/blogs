# A View, Already Built

Every VTK program that draws something starts by building the same thing: a
renderer, a render window, an interactor, an interactor style, some lights,
maybe an orientation marker, and the wiring between them. Then, for every
dataset, a mapper and an actor, and often a geometry filter in front of the
mapper. Here is the smallest version of that, for a sphere:

```python
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkRenderingCore import (
    vtkActor, vtkPolyDataMapper, vtkRenderer, vtkRenderWindow,
    vtkRenderWindowInteractor)
import vtkmodules.vtkInteractionStyle
import vtkmodules.vtkRenderingOpenGL2

sphere = vtkSphereSource()
mapper = vtkPolyDataMapper(input_connection=sphere.output_port)
actor = vtkActor(mapper=mapper)
actor.property.color = (1.0, 0.39, 0.28)
renderer = vtkRenderer()
renderer.AddActor(actor)
window = vtkRenderWindow()
window.AddRenderer(renderer)
interactor = vtkRenderWindowInteractor(render_window=window)
window.Render()
interactor.Start()
```

VTK's new `ViewsScivis` module is that assembly, already built. The same
sphere, with better lighting and a gradient background thrown in:

```python
from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingOpenGL2

view = vtkScivisView(window_title="Demo")
view.show(vtkSphereSource(), color="tomato")
view.Start()
```

This is the first of five blogs on the module: this one is about views and
what goes in them, the next ones are about color, volumes and annotations,
selection and widgets, and turning a script into an application.

TODO(Berk): the module is on master (after 9.7), but parts of what this
series uses are still on the views-scivis branches. Say which release, and
when it will all be in.

## show()

A view shows representations. A representation is a choice of how to show
something: the same dataset drawn as a surface and drawn as a volume is two
representations. `show()` makes one for its input, sets the properties it's
given, adds it to the view and returns it:

```python
>>> from vtkmodules.vtkFiltersSources import vtkConeSource, vtkCylinderSource, vtkSphereSource
>>> from vtkmodules.vtkViewsScivis import vtkScivisView
>>> import vtkmodules.vtkRenderingOpenGL2
>>> view = vtkScivisView(window_title="Shapes", size=(800, 500), use_light_kit=True)
>>> ball = view.show(vtkSphereSource(center=(-2, 0, 0), theta_resolution=32, phi_resolution=32),
...                  color="tomato", specular=0.4)
>>> cone = view.show(vtkConeSource(resolution=32), color="steel_blue",
...                  representation="surfacewithedges")
>>> can = view.show(vtkCylinderSource(center=(2, 0, 0), resolution=24), color="gold")
>>> len(view), ball.color
(3, (1.0, 0.3882, 0.2784))
```

A few things to note:

* Colors can be names (`vtkmodules.util.colors` has the list), or RGB
  tuples.
* `representation` takes a string: `"surface"`, `"wireframe"`, `"points"`,
  `"surfacewithedges"`, `"outline"` or `"featureedges"`.
* Every keyword can also be set later, as a property: `can.opacity = 0.5`.

## Short, but not shallow

A representation owns the objects it draws with: an actor, its property, a
mapper and a geometry filter. Its own API is deliberately small, so the
properties you'd look for on those objects are forwarded to them:

```python
>>> ball.specular, ball.specular_power
(0.4, 1.0)
>>> ball.feature_angle = 45
>>> ball.GetGeometryFilter().feature_angle
45.0
```

`specular` belongs to the actor's property and `feature_angle` to the geometry
filter, but you don't need to know that. What you can't do is go around the
representation: `ball.GetMapper()` raises `AttributeError`, on purpose. And a
misspelled keyword is an error, not a silently ignored argument:

```python
>>> view.show(vtkSphereSource(), colour="red")
Traceback (most recent call last):
  ...
ValueError: SurfaceRepresentation has no property 'colour'; looked in GetProperty(), GetGeometryFilter(), GetActor()
```

TODO(Berk): plain assignment isn't checked (`ball.colour = "red"` quietly
makes a Python attribute), an open question in your API notes. Worth a
sentence either way.

## The view is a container

A view holds representations, and acts like it:

```python
>>> [type(rep).__name__ for rep in view]
['SurfaceRepresentation', 'SurfaceRepresentation', 'SurfaceRepresentation']
>>> view[0] is ball
True
>>> view -= can
>>> len(view)
2
>>> view += can
>>> len(view)
3
```

`+=` adds a representation made some other way, say one configured before
there was a view to put it in.

## Light and camera

`use_light_kit=True` swapped the default headlight for a light kit (a key
light, a fill light, and back and head lights), and its settings are
properties of the view too:

```python
>>> view.key_light_warmth = 0.7
>>> view.light_kit.key_light_warmth
0.7
```

For the camera, the view has the standard directions, each of which also
frames the scene:

```python
>>> view.ViewIsometric()
>>> tuple(round(x, 3) for x in view.camera.direction_of_projection)
(-0.577, -0.577, -0.577)
```

`ViewPositiveX()` through `ViewNegativeZ()` are the other six. And the camera
itself is `view.camera`, for anything finer.

## A picture

Finally, getting a picture out is one call, through the view's exporter:

```python
>>> view.exporter.magnification = 2
>>> view.exporter.SaveScreenshot("shapes.png")
True
```

![Three shapes](images/shapes.png)

The images in this series are made the same way. The exporter can also
write the geometry out, as glTF, OBJ, VRML or X3D, which is for the last blog.

TODO(Berk): magnification doesn't scale text overlays or grid axes labels yet
(bug, in the Views Scivis todo), so the later posts' images are captured at
magnification 1.

In a script, `view.Start()` at the end opens the window and hands control to
the user. In my next blog, I will color things by their data, and let the
view explain the colors.

TODO(Berk): thanks.
