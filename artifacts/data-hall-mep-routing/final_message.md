The MEP coordination model for the data hall has been generated. The script `output/solution.py` constructs the IFC4 model, including the required spatial structure (`IfcProject` > `IfcSite` > `IfcBuilding` > `IfcBuildingStorey` > `IfcSpace`), and correctly links all elements (`IfcFurniture` for racks, `IfcBuildingElementProxy` for columns and services) to the storey using `IfcRelContainedInSpatialStructure`. The `output/reconciliation.json` file provides the requested design-quality diagnostic data.

- **Model:** `output/model.ifc`
- **Script:** `output/solution.py`
- **Diagnostics:** `output/reconciliation.json`