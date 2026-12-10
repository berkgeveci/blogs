My tasks:

- [x] VTK/Tcl
- [x] New pipeline syntax in Python
- [ ] Pythonic VTK vision
- [x] New arrays in Python
- [ ] Julia with VTK
- [x] VTK with trame
- [ ] VTK with imgui-bundle

Pythonic API series (planned 2026-09-24, in suggested order; reordered 2026-12-10):

- [x] Finish "VTK Arrays in Python, Reprise" (= New arrays in Python; move implicit arrays to their own post)
- [x] Why VTK Arrays Are Not NumPy Arrays (Anymore) (the "philosophy" follow-up; draft in vtk-arrays-not-numpy/)
- [x] Who Owns This Memory? (draft in vtk-arrays-memory/)
- [x] Arrays That Aren't There (draft in vtk-implicit-arrays/)
- [x] Math on Meshes (draft in vtk-math-on-meshes/)
- [x] Datasets Are Python Objects (draft in vtk-datasets-in-python/)
- [ ] Math Objects That Behave Like Math (draft in vtk-math-objects/; needs VTK nightly or VTK 10 (said at the top); !14043 and !14042 are in master; checked 2026-12-10, examples pass; teaser written; docx made 2026-12-10)
- [ ] Selections Are Sets (= Selections with set algebra; draft in vtk-selections/; needs VTK nightly or VTK 10 (said at the top); !14044 and !14063 are in master; checked 2026-12-10, examples pass; thanks Utkarsh; teaser written; docx made 2026-12-10)
- [ ] VTK Meets pandas and xarray (draft in vtk-pandas-xarray/)
  - Not blocked: the vtkXArrayCFReader time-index fix is in master (!14047, 2026-12-01).
    Checked 2026-12-10, examples pass. Open: to_xarray() is flat, thanks. Teaser points at "Pythonic VTK: why and how".
    Says VTK nightly or VTK 10 at the top.
  - Tests need pooch for xr.tutorial (now in ~/Work/uv-venvs/3.13);
    the tutorial files are cached in ~/Library/Caches/xarray_tutorial_data.
- [ ] Pythonic VTK: why and how (= Pythonic VTK vision; skip properties/kwargs/>>, the 9.4 kitware.com post has them)
- [ ] One Array, Many Pieces (= Composite and parallel data; draft in vtk-composite-and-parallel/)
  - POSTPONED 2026-12-10: fix the ghost handling in VTK first. `functions` reductions
    ignore vtkGhostType, so point-data sums and means count shared points twice.
    vtkGhostCellsGenerator(number_of_ghost_layers=0) marks the shared points (checked
    serial and 4 ranks); the reductions should skip them. See "functions reductions
    ignore ghost arrays" in ~/Work/Obsidian/Work/VTK/Python API tasks.md.
  - Its other fixes are in master (!14041, !14048, !14063, !14049); examples and the
    4-rank MPI script passed 2026-12-10. Open: where readers get a VTK with MPI (mpi4py
    no longer needed), thanks, teaser. Its opening calls the datasets post "my last
    blog"; fix that when it moves.
- [ ] Graphs and Molecules (split from 'Containers'; draft in vtk-graphs-molecules/; master-only; blocked on !14045, from_networkx/to_networkx string bugs and the __call__ sequence check, draft). The small containers (collections, vtkDataArraySelection, string/variant arrays) fold into the capstone.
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
  - [ ] 4. Pointing at Things (selector, per-representation selection, widgets) -- draft in vtk-views-4-pointing/; needs !14046 (widget assignments, draft)
  - [ ] 5. From Script to App (the view in imgui-bundle; export to glTF/OBJ) (= VTK with imgui-bundle) -- draft in vtk-views-5-app/; needs an app screenshot
- [ ] Python array API standard, units, vtk_express
