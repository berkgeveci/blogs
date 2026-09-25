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
- [ ] Pythonic VTK: why and how (= Pythonic VTK vision; skip properties/kwargs/>>, the 9.4 kitware.com post has them)
- [ ] Datasets are Python objects (points, cells, meshes from numpy; skip point_data basics, "a new take" has them)
- [ ] Math on meshes (util.functions: gradient, curl, cell quality, tensor ops)
- [ ] Composite and parallel data (VTKPartitionedArray, MPI reductions)
- [ ] VTK meets pandas and xarray
- [ ] Math objects that behave like math (vectors, colors, matrices, implicit functions)
- [ ] Selections with set algebra
- [ ] Containers that act like containers (collections, string arrays, networkx, ASE/RDKit)
- [ ] vtkPythonAlgorithm, twelve years later
- [ ] Parallel Python without MPI (pickling, free-threaded Python; measure first)
- [ ] DLPack: VTK arrays with PyTorch, CuPy and JAX (PARKED 2026-09-25: DLPack support needs more work; draft in vtk-dlpack/)

Later, when the code lands:

- [ ] Views and widgets (pair with imgui-bundle)
- [ ] Python array API standard, units, vtk_express
