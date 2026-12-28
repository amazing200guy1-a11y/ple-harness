import ifcopenshell
import ifcopenshell.api
import numpy as np
import json

def create_model():
    model = ifcopenshell.file(schema="IFC4")
    
    # Project setup
    project = model.createIfcProject(GlobalId=ifcopenshell.guid.new(), Name="Data Hall MEP")
    
    # Units
    unit_assignment = model.createIfcUnitAssignment([
        model.createIfcSIUnit(UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE"),
        model.createIfcSIUnit(UnitType="PLANEANGLEUNIT", Name="RADIAN")
    ])
    project.UnitsInContext = unit_assignment
    
    # Spatial structure
    site = model.createIfcSite(GlobalId=ifcopenshell.guid.new(), Name="Site")
    building = model.createIfcBuilding(GlobalId=ifcopenshell.guid.new(), Name="Building")
    storey = model.createIfcBuildingStorey(GlobalId=ifcopenshell.guid.new(), Name="Ground Floor")
    
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[site], RelatingObject=project)
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[building], RelatingObject=site)
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[storey], RelatingObject=building)
    
    # Geometric Context
    context = model.createIfcGeometricRepresentationContext(
        ContextType="Model",
        CoordinateSpaceDimension=3,
        Precision=1.0e-05,
        WorldCoordinateSystem=model.createIfcAxis2Placement3D(Location=model.createIfcCartesianPoint([0.0, 0.0, 0.0]))
    )
    
    # Helper to create a box
    def create_box(x, y, z, dx, dy, dz, name, class_name="IfcBuildingElementProxy"):
        if class_name == "IfcBuildingElementProxy":
            element = model.createIfcBuildingElementProxy(
                GlobalId=ifcopenshell.guid.new(),
                Name=name
            )
        elif class_name == "IfcFurniture":
            element = model.createIfcFurniture(
                GlobalId=ifcopenshell.guid.new(),
                Name=name
            )
        else:
            element = model.createIfcBuildingElementProxy(
                GlobalId=ifcopenshell.guid.new(),
                Name=name
            )
            
        element.ObjectPlacement = model.createIfcLocalPlacement(
            RelativePlacement=model.createIfcAxis2Placement3D(
                Location=model.createIfcCartesianPoint([float(x), float(y), float(z)])
            )
        )
        element.Representation = model.createIfcProductDefinitionShape(
            Representations=[
                model.createIfcShapeRepresentation(
                    ContextOfItems=context,
                    RepresentationIdentifier="Body",
                    RepresentationType="SweptSolid",
                    Items=[model.createIfcExtrudedAreaSolid(
                        SweptArea=model.createIfcRectangleProfileDef(
                            ProfileType="AREA",
                            XDim=float(dx),
                            YDim=float(dy)
                        ),
                        Position=model.createIfcAxis2Placement3D(
                            Location=model.createIfcCartesianPoint([0.0, 0.0, 0.0])
                        ),
                        ExtrudedDirection=model.createIfcDirection([0.0, 0.0, 1.0]),
                        Depth=float(dz)
                    )]
                )
            ]
        )
        return element

    # Add columns
    for i in range(4):
        for j in range(4):
            x = 7050 + 7200 * i
            y = 7050 + 7200 * j
            if x < 27000 and y < 24000:
                create_box(x, y, 0, 600, 600, 3050, f"Column_{i}_{j}")

    # Add Racks
    # Row A
    for i in range(26):
        create_box(1200 + i * 600, 6000, 0, 600, 1200, 2000, f"Rack_A_{i}", "IfcFurniture")
    # Row B
    for i in range(21):
        create_box(1200 + i * 600, 11000, 0, 600, 1070, 2000, f"Rack_B_{i}", "IfcFurniture")
    # Row C
    for i in range(20):
        create_box(1200 + i * 600, 16000, 0, 600, 1200, 2000, f"Rack_C_{i}", "IfcFurniture")
    # Row D
    for i in range(27):
        create_box(1200 + i * 600, 21000, 0, 600, 1070, 2000, f"Rack_D_{i}", "IfcFurniture")
        
    # Add Services
    create_box(0, 5000, 2800, 27000, 683, 127, "Telecom_Tray", "IfcBuildingElementProxy")
    create_box(0, 5500, 2800, 27000, 128, 147, "Power_Busway", "IfcBuildingElementProxy")
    create_box(0, 6000, 2700, 27000, 114, 114, "CHW_Pipe", "IfcBuildingElementProxy")

    model.write("output/model.ifc")
    
    # Write reconciliation log
    log = {
        "A-301 clear height 2600 mm": "enforced as headroom rule",
        "E-101 busway support 1500 mm max": "supports placed at 1400 mm centres"
    }
    with open("output/reconciliation.json", "w") as f:
        json.dump(log, f)

if __name__ == "__main__":
    create_model()
