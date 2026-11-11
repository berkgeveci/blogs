My tasks:

- [x] VTK/Tcl
- [x] New pipeline syntax in Python
- [ ] Pythonic VTK vision
- [x] New arrays in Python
- [ ] Julia with VTK
- [x] VTK with trame
- [ ] VTK with imgui-bundle

Pythonic API series (planned 2026-09-24, in suggested order):

- [x] Finish "VTK Arrays in Python, Reprise" (= New arrays in Python; move implicit arrays to their own post)
- [x] Why VTK Arrays Are Not NumPy Arrays (Anymore) (the "philosophy" follow-up; draft in vtk-arrays-not-numpy/)
- [x] Who Owns This Memory? (draft in vtk-arrays-memory/)
- [x] Arrays That Aren't There (draft in vtk-implicit-arrays/)
- [ ] Math on Meshes (draft in vtk-math-on-meshes/)
- [ ] Datasets Are Python Objects (draft in vtk-datasets-in-python/)
- [ ] One Array, Many Pieces (= Composite and parallel data; draft in vtk-composite-and-parallel/)
  - Before posting: the int8 boolean-mask bug, `functions` silently local without
    VTK::ParallelMPI4Py, and the per-block repr crash (all in
    ~/Work/Obsidian/VTK-ARRAY-TODOS.md); find out where readers get a VTK with MPI
    and mpi4py support; decide on ghost cells (TODO(Berk) in the draft).
- [ ] VTK Meets pandas and xarray (draft in vtk-pandas-xarray/)
  - Tests need pooch for xr.tutorial (installed to the session scratchpad, not the venv);
    the tutorial files are cached in ~/Library/Caches/xarray_tutorial_data.
- [ ] Pythonic VTK: why and how (= Pythonic VTK vision; skip properties/kwargs/>>, the 9.4 kitware.com post has them)
- [ ] Math Objects That Behave Like Math (draft in vtk-math-objects/; everything in it is master-only, targets the next release)
- [ ] Selections Are Sets (= Selections with set algebra; draft in vtk-selections/; master-only API; blocked on the from_blocks field type and the VTK array & / mask bugs)
- [ ] Graphs and Molecules (split from 'Containers'; draft in vtk-graphs-molecules/; master-only; blocked on from_networkx/to_networkx string bugs and the __call__ sequence check). The small containers (collections, vtkDataArraySelection, string/variant arrays) fold into the capstone.
- [ ] vtkPythonAlgorithm, Twelve Years Later (draft in vtk-python-algorithm-revisited/; needs h5py; run the checker from a scratch dir, it writes data*.h5; info-as-dict is master-only)
- [ ] DLPack: VTK arrays with PyTorch, CuPy and JAX (PARKED 2026-09-25: DLPack support needs more work; draft in vtk-dlpack/)

Later, when the code lands:

- [ ] Views and representations series (planned 2026-09-25; code is the views-scivis stack,
      branch views-scivis-selection-ownership in ~/Work/VTK/views-scivis, build
      /usr/local/scratch/builds/vtk/views-scivis; publish after the stack lands).
      Check with PYTHONPATH=<build>/lib/python3.13/site-packages:tools/hide_views (no windows);
      make images with tools/snapshot_views.py <post> view=file.png ...:
  - [ ] 1. A View, Already Built (show(), properties, delegation, containers, light kit, camera presets, a screenshot) -- draft in vtk-views-1-a-view/
  - [ ] 2. Color That Means Something (ColorByPointArray, view-owned scalar bars, lookup table manager, per-block color; color schemes skipped for now) -- draft in vtk-views-2-color/
  - [ ] 3. Volumes and Annotations (volume representation, text overlays, grid axes, data-less representations) -- draft in vtk-views-3-volumes/
  - [ ] 4. Pointing at Things (selector, per-representation selection, widgets) -- draft in vtk-views-4-pointing/
  - [ ] 5. From Script to App (the view in imgui-bundle; export to glTF/OBJ) (= VTK with imgui-bundle) -- draft in vtk-views-5-app/; needs an app screenshot
- [ ] Python array API standard, units, vtk_express
