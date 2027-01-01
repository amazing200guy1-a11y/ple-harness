
import ifcopenshell
import ifcopenshell.api
import json

def create_ifc_file(filename):
    model = ifcopenshell.file(schema="IFC4")
    
    # Project
    project = model.createIfcProject(GlobalId=ifcopenshell.guid.new(), Name="Data Hall")
    context = model.createIfcGeometricRepresentationContext(ContextType="Model", CoordinateSpaceDimension=3, Precision=1e-5)
    project.RepresentationContexts = [context]
    
    # Site, Building, Storey
    site = model.createIfcSite(GlobalId=ifcopenshell.guid.new(), Name="Site")
    building = model.createIfcBuilding(GlobalId=ifcopenshell.guid.new(), Name="Building")
    storey = model.createIfcBuildingStorey(GlobalId=ifcopenshell.guid.new(), Name="Level 0", Elevation=0.0)
    
    # Aggregates
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatingObject=project, RelatedObjects=[site])
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatingObject=site, RelatedObjects=[building])
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatingObject=building, RelatedObjects=[storey])
    
    # Helper to create a box with ObjectPlacement
    def create_box(name, x, y, z, dx, dy, dz, class_name="IfcBuildingElementProxy"):
        placement = model.createIfcLocalPlacement(RelativePlacement=model.createIfcAxis2Placement3D(Location=model.createIfcCartesianPoint((float(x), float(y), float(z)))))
        profile = model.createIfcRectangleProfileDef(ProfileType="AREA", ProfileName="Rect", Position=model.createIfcAxis2Placement2D(Location=model.createIfcCartesianPoint((0.0, 0.0))), XDim=float(dx), YDim=float(dy))
        extrusion_placement = model.createIfcAxis2Placement3D(Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0)), Axis=model.createIfcDirection((0.0, 0.0, 1.0)), RefDirection=model.createIfcDirection((1.0, 0.0, 0.0)))
        extrusion = model.createIfcExtrudedAreaSolid(SweptArea=profile, Position=extrusion_placement, ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)), Depth=float(dz))
        shape_rep = model.createIfcShapeRepresentation(ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[extrusion])
        product_def_shape = model.createIfcProductDefinitionShape(Representations=[shape_rep])
        
        if class_name == "IfcFurniture":
            return model.createIfcFurniture(GlobalId=ifcopenshell.guid.new(), Name=name, ObjectPlacement=placement, Representation=product_def_shape)
        else:
            return model.createIfcBuildingElementProxy(GlobalId=ifcopenshell.guid.new(), Name=name, ObjectPlacement=placement, Representation=product_def_shape)

    # Add elements
    r1 = create_box("Rack-A01", 2000.0, 2000.0, 0.0, 600.0, 1200.0, 2000.0, "IfcFurniture")
    c1 = create_box("Col-1", 8400.0, 8400.0, 0.0, 600.0, 600.0, 3600.0)
    b1 = create_box("Busway-RowA", 0.0, 2000.0, 3000.0, 27000.0, 200.0, 200.0)
    
    # Correctly link elements to the storey
    model.createIfcRelContainedInSpatialStructure(GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[r1, c1, b1])
    
    model.write(filename)

def create_reconciliation():
    data = {"notes": "Extracted from A-101, A-301, M-101, E-101", "clearances": {"sprinkler_deflector": 460, "pdu_clearance": 1800, "tray_busway_separation": 300}}
    with open("output/reconciliation.json", "w") as f:
        json.dump(data, f, indent=4)

if __name__ == "__main__":
    create_ifc_file("output/model.ifc")
    create_reconciliation()
