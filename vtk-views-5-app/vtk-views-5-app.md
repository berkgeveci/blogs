# From Script to App

In every blog in this series so far, a view ended with `view.Start()`, which
opens VTK's own window and hands it to the user. That's fine for a script. An
application has more around the picture: controls, panels, other windows, and
somewhere to put the results. This last blog is about the two ends of that:
getting a scene out of a view, and putting a view inside an application.

## Getting the scene out

In the [first blog](../vtk-views-1-a-view/vtk-views-1-a-view.md), I saved a
screenshot with the view's exporter. The exporter can also hand the picture
back instead of writing it, as an image dataset:

```python
>>> import numpy as np
>>> from vtkmodules.vtkFiltersSources import vtkConeSource
>>> from vtkmodules.vtkViewsScivis import vtkScivisView
>>> import vtkmodules.vtkRenderingOpenGL2
>>> view = vtkScivisView(size=(640, 480))
>>> cone = view.show(vtkConeSource(resolution=48), color='tomato', specular=0.4)
>>> view.ResetCamera()
>>> image = view.exporter.CaptureImage()
>>> image.dimensions
(640, 480, 1)
>>> pixels = np.asarray(image.point_data['ImageScalars']).reshape(480, 640, 3)
>>> pixels.dtype, pixels.shape
(dtype('uint8'), (480, 640, 3))
```

That's an RGB array numpy, Pillow or matplotlib can use directly, rows first
(see my [datasets blog](../vtk-datasets-in-python/vtk-datasets-in-python.md)
for why the dimensions are reversed). The first row is the bottom of the
picture, as in all of VTK's images. With a transparent background, there's an
alpha channel too:

```python
>>> view.exporter.transparent_background = True
>>> rgba = np.asarray(view.exporter.CaptureImage().point_data['ImageScalars']).reshape(480, 640, 4)
>>> int(rgba[0, 0, 3]), int(rgba[240, 320, 3])
(0, 255)
>>> view.gradient_background
True
```

The corner is transparent and the cone isn't. Turning the background off for
the capture doesn't change the view: it's put back afterwards.

The geometry can go out too, for other tools to open. The file name picks
the format:

```python
>>> view.exporter.ExportScene('cone.gltf'), view.exporter.ExportScene('cone.obj')
(True, True)
```

glTF, OBJ, VRML and X3D are supported, and a name the exporter doesn't know
is refused with an error, rather than half written.

TODO(Berk): `magnification` doesn't scale text overlays or grid axes labels
yet (bug, in the Views Scivis todo), so captures with annotations should stay
at magnification 1 for now. And `ExportScene` may be renamed `SaveScene`
(review follow-up).

## A view in an application

Any GUI toolkit that can show an OpenGL texture can show a view. For Python,
[imgui-bundle](https://github.com/pthom/imgui_bundle) is a good fit: an
immediate mode GUI, where every frame the program says what's on screen and
reads back what the user changed. VTK's examples include a small helper for
it, `vtk_viewer.py` in `Examples/GUI/Imgui`. It moves the view into a render
window that draws into a texture, draws the texture in an imgui window, and
passes the mouse on to the view. Here is a complete application: a sphere,
with controls for its opacity and for the key light.

```python
from imgui_bundle import imgui
from vtk_viewer import VtkViewer          # from VTK's Examples/GUI/Imgui

from vtkmodules.vtkFiltersSources import vtkSphereSource
from vtkmodules.vtkViewsScivis import vtkScivisView
import vtkmodules.vtkRenderingOpenGL2

view = vtkScivisView(use_light_kit=True)
ball = view.show(vtkSphereSource(theta_resolution=64, phi_resolution=64),
                 color='steel_blue', specular=0.4)
viewer = VtkViewer(view=view)


def gui():
    imgui.begin("Controls")
    _, ball.opacity = imgui.slider_float("Opacity", ball.opacity, 0.0, 1.0)
    _, view.key_light_intensity = imgui.slider_float(
        "Key light", view.key_light_intensity, 0.0, 2.0)
    if imgui.button("Isometric"):
        view.ViewIsometric()
    imgui.end()

    imgui.begin("View")
    viewer.draw_viewport()
    imgui.end()


viewer.run(custom_gui=gui, title="Sphere")
```

A few things to note:

* There are no callbacks. A slider shows the property's value and gives back
  the new one, every frame, so a control is one line. This is where views
  having their settings as properties pays off.
* Everything from the earlier blogs works inside the application: coloring and
  scalar bars, volumes and annotations, and, since the mouse goes to the view,
  camera interaction, selection and widgets.
* The examples in `Examples/GUI/Imgui` do more, one per part of the module:
  lighting and materials, scalar bars, volumes, selection, and widgets.

TODO(Berk): a screenshot of this app (it needs a real window, so I didn't take
one headless). Also say that `vtk_viewer.py` is an example helper, not part of
VTK, or decide whether it should become part of VTK.

For the web, trame does the same job; see my
[trame blog](../basic-trame/basic-trame.md). TODO(Berk): check how a view
plugs into trame (its `render_window` into a trame view?) before saying more.

That's the end of the series. A view is the renderer, window, interactor,
lights, color maps, scalar bars, selection and widgets that every VTK program
used to build by hand, and it's ready for data the moment it's made.

TODO(Berk): thanks. Next-post teaser (the "Why Pythonic VTK?" capstone?).
