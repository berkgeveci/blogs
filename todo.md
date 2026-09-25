My tasks:

- [x] VTK/Tcl
- [x] New pipeline syntax in Python
- [ ] Pythonic VTK vision
- [ ] New arrays in Python
- [ ] Julia with VTK
- [x] VTK with trame
- [ ] VTK with imgui-bundle

Pythonic API series (planned 2026-09-24, in suggested order):

- [ ] Finish "VTK Arrays in Python, Reprise" (= New arrays in Python; move implicit arrays to their own post)
- [ ] Why VTK Arrays Are Not NumPy Arrays (Anymore) (the "philosophy" follow-up; draft in vtk-arrays-not-numpy/)
- [ ] Who Owns This Memory? (draft in vtk-arrays-memory/)
- [ ] Arrays That Aren't There (draft in vtk-implicit-arrays/)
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
- [ ] Containers that act like containers (collections, string arrays, networkx, ASE/RDKit)
- [ ] vtkPythonAlgorithm, Twelve Years Later (draft in vtk-python-algorithm-revisited/; needs h5py; run the checker from a scratch dir, it writes data*.h5; info-as-dict is master-only)
- [ ] Parallel Python without MPI (pickling, free-threaded Python; measure first)
  - Pickling every data object (AMR, PDC, override classes) is unverified; the claim
    was taken out of the datasets post. Check list in
    ~/Work/Obsidian/VTK-ARRAY-TODOS.md (Data model).
- [ ] DLPack: VTK arrays with PyTorch, CuPy and JAX (PARKED 2026-09-25: DLPack support needs more work; draft in vtk-dlpack/)

Later, when the code lands:

- [ ] Views and widgets (pair with imgui-bundle)
- [ ] Python array API standard, units, vtk_express
