import ifcopenshell
import sys
import time

def create_ifc_model(filename):
    model = ifcopenshell.file(schema="IFC4")
    
    # Project setup
    project = model.createIfcProject(GlobalId=ifcopenshell.guid.new(), Name="Data Hall 1")
    geom_ctx = model.createIfcGeometricRepresentationContext(ContextType="Model", CoordinateSpaceDimension=3, Precision=1e-05)
    project.RepresentationContexts = [geom_ctx]
    
    # OwnerHistory
    person = model.createIfcPerson("User", "User", None, None, None, None, None, None)
    org = model.createIfcOrganization("Org", "Org", None, None, None)
    person_org = model.createIfcPersonAndOrganization(person, org, None)
    
    app_org = model.createIfcOrganization("Dev", "Dev", None, None, None)
    app = model.createIfcApplication(app_org, "1.0", "App", "AppID")
    
    # Fix: Ensure LastModifiedDate is provided if ChangeAction is set
    now = int(time.time())
    owner_history = model.createIfcOwnerHistory(
        person_org,
        app,
        None,
        "ADDED",
        now,
        None,
        None,
        now
    )
    
    # Units
    unit_assignment = model.createIfcUnitAssignment([
        model.createIfcSIUnit(UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE"),
        model.createIfcSIUnit(UnitType="PLANEANGLEUNIT", Name="RADIAN")
    ])
    project.UnitsInContext = unit_assignment
    
    # Site, Building, Storey
    site = model.createIfcSite(GlobalId=ifcopenshell.guid.new(), Name="Site", OwnerHistory=owner_history)
    building = model.createIfcBuilding(GlobalId=ifcopenshell.guid.new(), Name="Building", OwnerHistory=owner_history)
    storey = model.createIfcBuildingStorey(GlobalId=ifcopenshell.guid.new(), Name="Level 0", Elevation=0.0, OwnerHistory=owner_history)
    
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[site], RelatingObject=project)
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[building], RelatingObject=site)
    model.createIfcRelAggregates(GlobalId=ifcopenshell.guid.new(), RelatedObjects=[storey], RelatingObject=building)
    
    # Column
    axis = model.createIfcCartesianPoint((0.0, 0.0, 0.0))
    placement = model.createIfcLocalPlacement(RelativePlacement=model.createIfcAxis2Placement3D(Location=axis))
    
    profile = model.createIfcRectangleProfileDef(ProfileType="AREA", XDim=600.0, YDim=600.0)
    extrusion = model.createIfcExtrudedAreaSolid(SweptArea=profile, Position=model.createIfcAxis2Placement3D(Location=model.createIfcCartesianPoint((0.0, 0.0, 0.0))), ExtrudedDirection=model.createIfcDirection((0.0, 0.0, 1.0)), Depth=3050.0)
    
    shape_rep = model.createIfcShapeRepresentation(
        ContextOfItems=geom_ctx, 
        RepresentationIdentifier="Body", 
        RepresentationType="SweptSolid", 
        Items=[extrusion]
    )
    
    product_shape = model.createIfcProductDefinitionShape(Representations=[shape_rep])
    
    column = model.createIfcColumn(
        GlobalId=ifcopenshell.guid.new(), 
        OwnerHistory=owner_history,
        Name="Col-01", 
        ObjectPlacement=placement, 
        Representation=product_shape
    )
    
    model.createIfcRelContainedInSpatialStructure(GlobalId=ifcopenshell.guid.new(), RelatedElements=[column], RelatingStructure=storey)
    
    model.write(filename)

if __name__ == "__main__":
    output_path = sys.argv[1] if len(sys.argv) > 1 else "output/model.ifc"
    create_ifc_model(output_path)
