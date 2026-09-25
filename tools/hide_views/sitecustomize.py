"""For checking blog posts: make every vtkScivisView render without showing a window."""
import vtkmodules.vtkRenderingOpenGL2  # noqa: F401
import vtkmodules.vtkViewsScivis  # noqa: F401  (loads the override classes)
from vtkmodules.util.views_scivis import ScivisView

_orig_init = ScivisView.__init__


def _init(self, *args, **kwargs):
    _orig_init(self, *args, **kwargs)
    if not (args and isinstance(args[0], str)):
        self.render_window.show_window = False


ScivisView.__init__ = _init
