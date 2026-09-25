# Volumes and Annotations

So far in this series, everything in a view has been a surface: shapes in the
[first blog](../vtk-views-1-a-view/vtk-views-1-a-view.md), colored by data in
the [second](../vtk-views-2-color/vtk-views-2-color.md). This one is about the
two other kinds of things a view shows: volumes, for data a surface can't
show, and annotations, which have no data behind them at all.

## Volumes

A surface shows the outside of something. For a field that fills space, like
the wavelet, a volume rendering shows all of it at once, with each value given
a color and a transparency. `show()` makes a surface unless it's told
otherwise, and `"volume"` tells it otherwise:

```python
>>> from vtkmodules.vtkImagingCore import vtkRTAnalyticSource
>>> from vtkmodules.vtkViewsScivis import (vtkGridAxesRepresentation, vtkScivisView,
...                                        vtkTextOverlayRepresentation)
>>> import vtkmodules.vtkRenderingOpenGL2
>>> import vtkmodules.vtkRenderingVolumeOpenGL2
>>> view = vtkScivisView(size=(800, 600))
>>> wavelet = vtkRTAnalyticSource(whole_extent=(-20, 20, -20, 20, -20, 20))
>>> volume = view.show(wavelet, 'volume', scalar_opacity_unit_distance=1.5)
>>> outline = view.show(wavelet, representation='outline', color='white')
>>> view.ViewIsometric()
>>> [bar.title for bar in view.scalar_bars]
['RTData']
```

<!-- snapshot view=volume.png -->

![A volume and its outline](images/volume.png)

A few things to note:

* We didn't have to design a transfer function. The volume makes its color
  and opacity functions from the data, so there is something to look at
  before anything is configured. They are `volume.color_transfer_function`
  and `volume.scalar_opacity` for anything you want to change.
* The same wavelet is also shown as an outline. A dataset can be in a view
  any number of times, as different representations.
* The volume got a scalar bar, like a surface would. It colors through its
  own transfer functions rather than the view's shared lookup table, so the
  bar shows those.

`scalar_opacity_unit_distance` sets how far light travels through the volume
before a given opacity is reached. Smaller values make the volume more
opaque.

TODO(Berk): a sentence on the mapper (the representation picks a GPU ray
caster through vtkSmartVolumeMapper?) if you think readers will ask.

## Annotations

Text and axes are things a view shows too, and they are added the same way:

```python
>>> view += vtkTextOverlayRepresentation(text='RTData, 41 x 41 x 41', position=(20, 560),
...                                      font_size=22, color='white')
>>> axes = vtkGridAxesRepresentation(padding=0.05, x_title='x', y_title='y', z_title='z')
>>> view += axes
>>> view -= outline
>>> len(view)
3
>>> view.Render()
>>> tuple(round(b, 2) for b in axes.grid_axes_actor.grid_bounds)
(-21.0, 21.0, -21.0, 21.0, -21.0, 21.0)
```

<!-- snapshot view=annotated.png -->

![The volume with text and grid axes](images/annotated.png)

The text sits over the scene at a fixed spot in the window, in pixels from
the lower left corner. The grid axes sit in the scene, around it, with a bit
of padding. And they follow it:

```python
>>> wavelet.whole_extent = (-10, 30, -20, 20, -5, 5)
>>> view.Render()
>>> tuple(round(b, 2) for b in axes.grid_axes_actor.grid_bounds)
(-11.0, 31.0, -21.0, 21.0, -5.25, 5.25)
```

Change the data, and the axes change with it. The axes don't know about the
wavelet. The view tells them whenever the bounds of everything it shows
change, and they adjust.

TODO(Berk): the grid axes are still a prototype on the views-scivis-grid-axes
branch. Check this section against what lands.

## Representations without data

Text and axes have no input, no array to color by, nothing to select. So the
module has two base classes: `vtkScivisRepresentation`, for anything a view
can show, and `vtkScivisDataRepresentation`, for representations of data.
Being showable takes two methods, to set and get visibility. Representing
data takes six more: its bounds, which array it draws and with what range, and
the color map to draw it with. An annotation only pays for what it uses, and
the view treats the two kinds accordingly: it doesn't make scalar bars for
annotations, and they don't move the camera.

In my next blog, I will point at things: selecting what's under the mouse,
and the widgets you drag around the scene.

TODO(Berk): thanks.
