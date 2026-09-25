# Graphs and Molecules

VTK is mostly known for meshes, but it also has graphs (`vtkGraph` and its
subclasses, including trees) and molecules (`vtkMolecule`, which is a graph
of atoms and bonds). Python has excellent libraries for both: networkx for
graphs, ASE and RDKit for atoms and molecules. VTK's graphs and molecules
now convert to and from all three, so each library can do what it's good at.

## Graphs

Here is a graph you may not have thought of as one: the edges of a mesh.
Let's make a sphere, pull out its edges, and build a graph from them, with
the edge lengths as edge data:

```python
>>> import numpy as np
>>> import networkx as nx
>>> from vtkmodules import vtkCommonDataModel as data_model
>>> from vtkmodules import vtkFiltersCore as filters_core
>>> from vtkmodules import vtkFiltersSources as sources
>>> sphere = sources.vtkSphereSource(radius=1, theta_resolution=64, phi_resolution=32)()
>>> wires = filters_core.vtkExtractEdges(use_all_points=True)(sphere)
>>> pairs = wires.lines.connectivity_array.reshape(-1, 2)
>>> xyz = np.asarray(wires.points.data)
>>> graph = data_model.vtkMutableUndirectedGraph()
>>> graph.edges = pairs
>>> graph.edge_data = {'length': np.linalg.norm(xyz[pairs[:, 0]] - xyz[pairs[:, 1]], axis=1)}
>>> graph
vtkMutableUndirectedGraph(1922 vertices, 5760 edges)
```

Setting `edges` from an `(n, 2)` array of vertex ids builds the whole graph
at once. (`use_all_points` keeps the mesh's point ids, so graph vertex `i` is
mesh point `i`.) Now networkx can find the shortest path along the mesh from the
north pole to the south pole:

```python
>>> G = graph.to_networkx()
>>> north, south = int(xyz[:, 2].argmax()), int(xyz[:, 2].argmin())
>>> path = nx.shortest_path(G, north, south, weight='length')
>>> nx.path_weight(G, path, 'length'), np.pi
(3.140248455107212, 3.141592653589793)
```

A hair shorter than half the circumference, because the path follows straight
edges, which cut the sphere's corners. The graph's vertices are the mesh's
points, so the answer goes straight back onto the mesh:

```python
>>> sphere.point_data['on_path'] = np.isin(np.arange(sphere.number_of_points), path).astype(np.int8)
>>> int(sphere.point_data['on_path'].sum())
32
```

Graphs also come the other way, and act like graphs once they are in VTK:

```python
>>> ring = data_model.vtkMutableUndirectedGraph()
>>> ring.from_networkx(nx.cycle_graph(5))
>>> ring, list(ring.neighbors(0))
(vtkMutableUndirectedGraph(5 vertices, 5 edges), [1, 4])
```

TODO(Berk): `from_networkx()` can't handle string attributes yet, so
networkx's own `karate_club_graph()` fails (its `club` attribute). It also
drops nodes without edges, and `to_networkx()` fails on a `vtkStringArray`.
All in the array TODOs; fix before posting so the karate club can be the
example here.

## Molecules

ASE builds molecules and crystals, but its atoms have no bonds. RDKit knows
all about bonds, but needs them to be there. VTK can sit in the middle:

```python
>>> import ase.build
>>> from rdkit import Chem
>>> from vtkmodules.vtkDomainsChemistry import vtkSimpleBondPerceiver
>>> ethanol = data_model.vtkMolecule().from_ase(ase.build.molecule('CH3CH2OH'))
>>> ethanol
vtkMolecule(C2H6O, 9 atoms, 0 bonds)
>>> ethanol = (ethanol >> vtkSimpleBondPerceiver())()
>>> ethanol
vtkMolecule(C2H6O, 9 atoms, 8 bonds)
>>> Chem.MolToSmiles(Chem.RemoveHs(ethanol.to_rdkit(sanitize=True)))
'CCO'
```

ASE gave us the atoms and their positions, VTK found the bonds from the
distances between atoms, and RDKit recognized the result as ethanol.

And the other way: RDKit can make 3D coordinates from a SMILES string, and
VTK takes the molecule with its bond orders, ready for `vtkMoleculeMapper`
to draw:

```python
>>> from rdkit.Chem import AllChem
>>> caffeine = Chem.AddHs(Chem.MolFromSmiles('Cn1cnc2c1c(=O)n(C)c(=O)n2C'))
>>> AllChem.EmbedMolecule(caffeine, randomSeed=7)
0
>>> mol = data_model.vtkMolecule().from_rdkit(caffeine)
>>> mol, mol.positions.shape
(vtkMolecule(C8H10N4O2, 24 atoms, 25 bonds), (24, 3))
>>> sorted(set(mol.bond_orders.tolist()))
[1, 2, 4]
```

Single, double and aromatic (4) bonds survive the trip. Small molecules can
also be built directly, from symbols and positions:

```python
>>> water = data_model.vtkMolecule(symbols=['O', 'H', 'H'],
...                                positions=[[0, 0, 0], [0.757, 0.586, 0], [-0.757, 0.586, 0]])
>>> water.formula, len(water)
('H2O', 3)
```

TODO(Berk): `vtkSimpleBondPerceiver()(ethanol)` fails today: the generated
`__call__` treats anything with `__getitem__` as a sequence of inputs, and
molecules now have `__getitem__`. Hence the `>>` above. C++ wrapper fix, in
the array TODOs.

TODO(Berk): everything here is master-only (graph.py and molecule.py, both
yours, 2026); say which release.

TODO(Berk): next-post teaser.
