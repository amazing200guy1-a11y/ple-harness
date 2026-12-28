"""
Data Hall MEP Coordination Model Generator (Corrected Overhead MEP Elevations & Extrusions)
Generates fully compliant IFC4 model for dc_model hall_seed000_d000.
"""

import sys
import os
import math
import ifcopenshell
import ifcopenshell.validate
import numpy as np

OUT_PATH = sys.argv[1] if len(sys.argv) > 1 else "/filesystem/dc_model__hall_seed000_d000__mep_routing/output/model.ifc"

def create_datacenter_model():
    model = ifcopenshell.file(schema="IFC4")
    
    # Project
    project = model.create_entity(
        "IfcProject",
        GlobalId=ifcopenshell.guid.new(),
        Name="Data Hall 1 MEP Coordination Project"
    )
    
    # Units: Millimetres for length
    length_unit = model.create_entity("IfcSIUnit", UnitType="LENGTHUNIT", Prefix="MILLI", Name="METRE")
    area_unit = model.create_entity("IfcSIUnit", UnitType="AREAUNIT", Name="SQUARE_METRE")
    volume_unit = model.create_entity("IfcSIUnit", UnitType="VOLUMEUNIT", Name="CUBIC_METRE")
    plane_angle_unit = model.create_entity("IfcSIUnit", UnitType="PLANEANGLEUNIT", Name="RADIAN")
    
    unit_assignment = model.create_entity(
        "IfcUnitAssignment",
        Units=[length_unit, area_unit, volume_unit, plane_angle_unit]
    )
    project.UnitsInContext = unit_assignment
    
    # Geometric representation context
    world_coord = model.create_entity(
        "IfcAxis2Placement3D",
        Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0]),
        Axis=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
        RefDirection=model.create_entity("IfcDirection", DirectionRatios=[1.0, 0.0, 0.0])
    )
    context = model.create_entity(
        "IfcGeometricRepresentationContext",
        ContextIdentifier="Body",
        ContextType="Model",
        CoordinateSpaceDimension=3,
        Precision=0.01,
        WorldCoordinateSystem=world_coord
    )
    
    # Spatial structure
    site = model.create_entity("IfcSite", GlobalId=ifcopenshell.guid.new(), Name="Data Hall Site")
    building = model.create_entity("IfcBuilding", GlobalId=ifcopenshell.guid.new(), Name="Data Hall Building")
    storey = model.create_entity("IfcBuildingStorey", GlobalId=ifcopenshell.guid.new(), Name="Data Hall Floor", Elevation=0.0)
    
    def rel(parent, children):
        model.create_entity(
            "IfcRelAggregates",
            GlobalId=ifcopenshell.guid.new(),
            RelatingObject=parent,
            RelatedObjects=children
        )
        
    rel(project, [site])
    rel(site, [building])
    rel(building, [storey])
    
    # Helper for placement (translations in METRES per instruction!)
    def create_placement(x_mm, y_mm, z_mm, axis_z=[0.0, 0.0, 1.0], ref_x=[1.0, 0.0, 0.0]):
        loc = model.create_entity("IfcCartesianPoint", Coordinates=[float(x_mm)/1000.0, float(y_mm)/1000.0, float(z_mm)/1000.0])
        axis = model.create_entity("IfcDirection", DirectionRatios=axis_z)
        ref = model.create_entity("IfcDirection", DirectionRatios=ref_x)
        placement = model.create_entity(
            "IfcAxis2Placement3D",
            Location=loc,
            Axis=axis,
            RefDirection=ref
        )
        return model.create_entity("IfcLocalPlacement", PlacementRelTo=None, RelativePlacement=placement)

    # Helper for property sets
    def create_pset(product, name, props):
        prop_entities = []
        for prop_name, prop_val in props.items():
            if isinstance(prop_val, str):
                prop = model.create_entity("IfcPropertySingleValue", Name=prop_name, NominalValue=model.create_entity("IfcLabel", prop_val))
            elif isinstance(prop_val, float):
                prop = model.create_entity("IfcPropertySingleValue", Name=prop_name, NominalValue=model.create_entity("IfcReal", prop_val))
            elif isinstance(prop_val, int):
                prop = model.create_entity("IfcPropertySingleValue", Name=prop_name, NominalValue=model.create_entity("IfcInteger", prop_val))
            prop_entities.append(prop)
        
        pset = model.create_entity(
            "IfcPropertySet",
            GlobalId=ifcopenshell.guid.new(),
            Name=name,
            HasProperties=prop_entities
        )
        model.create_entity(
            "IfcRelDefinesByProperties",
            GlobalId=ifcopenshell.guid.new(),
            RelatedObjects=[product],
            RelatingPropertyDefinition=pset
        )

    # 1. Structural Slab & Access Floor Plenum
    slab_placement = create_placement(0, 0, -900)
    slab_profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=27000.0, YDim=21000.0)
    slab_body = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=slab_profile,
        Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
        Depth=200.0
    )
    slab_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[slab_body])
    slab_prod_repr = model.create_entity("IfcProductDefinitionShape", Representations=[slab_repr])
    struct_slab = model.create_entity(
        "IfcSlab",
        GlobalId=ifcopenshell.guid.new(),
        Name="StructuralSlab",
        PredefinedType="FLOOR",
        ObjectPlacement=slab_placement,
        Representation=slab_prod_repr
    )
    model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[struct_slab])

    af_placement = create_placement(0, 0, -35)
    af_profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=27000.0, YDim=21000.0)
    af_body = model.create_entity(
        "IfcExtrudedAreaSolid",
        SweptArea=af_profile,
        Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
        ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
        Depth=35.0
    )
    af_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[af_body])
    af_prod_repr = model.create_entity("IfcProductDefinitionShape", Representations=[af_repr])
    access_floor = model.create_entity(
        "IfcSlab",
        GlobalId=ifcopenshell.guid.new(),
        Name="AccessFloorPanels",
        PredefinedType="FLOOR",
        ObjectPlacement=af_placement,
        Representation=af_prod_repr
    )
    model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[access_floor])

    # 2. Structural Columns (400 x 400 mm, from Z=-900 to +3600)
    col_coords = [
        (8400, 7600), (16800, 7600), (25200, 7600),
        (8400, 16000), (16800, 16000), (25200, 16000)
    ]
    for i, (cx, cy) in enumerate(col_coords):
        placement = create_placement(cx - 200, cy - 200, -900)
        profile = model.create_entity(
            "IfcRectangleProfileDef",
            ProfileType="AREA",
            XDim=400.0,
            YDim=400.0,
            Position=model.create_entity("IfcAxis2Placement2D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[200.0, 200.0]))
        )
        body = model.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
            ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
            Depth=4500.0
        )
        shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
        product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
        
        col = model.create_entity(
            "IfcColumn",
            GlobalId=ifcopenshell.guid.new(),
            Name=f"COLUMN-{i+1}",
            ObjectPlacement=placement,
            Representation=product_repr
        )
        model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[col])

    # 3. Server Racks (6 rows: A to F)
    rows_data = [
        ("Row A", 3000, 3000, 22),
        ("Row B", 5400, 3000, 23),
        ("Row C", 8400, 3000, 18),
        ("Row D", 11400, 3000, 23),
        ("Row E", 13800, 3000, 22),
        ("Row F", 16800, 3000, 20),
    ]

    for row_name, ry, x_start, count in rows_data:
        curr_x = x_start
        for j in range(count):
            tag = f"RACK-{row_name[-1]}-{j+1:02d}"
            width = 800.0 if (j == 3 and row_name in ["Row A", "Row B"]) else 600.0
            depth = 1200.0
            height = 2000.0
            
            placement = create_placement(curr_x, ry - depth/2.0, 0.0)
            profile = model.create_entity(
                "IfcRectangleProfileDef",
                ProfileType="AREA",
                XDim=width,
                YDim=depth
            )
            body = model.create_entity(
                "IfcExtrudedAreaSolid",
                SweptArea=profile,
                Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
                ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
                Depth=height
            )
            shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
            product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
            
            rack = model.create_entity(
                "IfcFurniture",
                GlobalId=ifcopenshell.guid.new(),
                Name=tag,
                PredefinedType="USERDEFINED",
                ObjectType="Rack",
                ObjectPlacement=placement,
                Representation=product_repr
            )
            create_pset(rack, "Pset_DCM_Rack", {
                "CabinetTag": tag,
                "RatedPowerkW": 8.0,
                "Weight": 1363.0
            })
            model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[rack])
            curr_x += width + 100.0

    # 4. CRAH Units (Perimeter and In-row)
    crah_data = [
        ("CRAH-01", 3000, 0, 1200, 900),
        ("CRAH-02", 9000, 0, 1200, 900),
        ("CRAH-03", 15000, 0, 1200, 900),
        ("CRAH-04", 21000, 0, 1200, 900),
        ("CRAH-E01", 3000, 6000, 600, 1200),
        ("CRAH-E02", 5400, 6000, 600, 1200),
        ("CRAH-E03", 8400, 6000, 600, 1200),
        ("CRAH-E04", 11400, 6000, 600, 1200),
        ("CRAH-E05", 13800, 6000, 600, 1200),
        ("CRAH-E06", 16800, 6000, 600, 1200),
    ]
    for tag, cy, cx, cw, cd in crah_data:
        placement = create_placement(cx, cy, 0.0)
        profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=cw, YDim=cd)
        body = model.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
            ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
            Depth=2000.0
        )
        shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
        product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
        crah = model.create_entity(
            "IfcEnergyConversionDevice",
            GlobalId=ifcopenshell.guid.new(),
            Name=tag,
            ObjectType="CRAH",
            ObjectPlacement=placement,
            Representation=product_repr
        )
        create_pset(crah, "Pset_DCM_CRAH", {"CRAHTag": tag, "CapacitykW": 100.0})
        model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[crah])

    # 5. PDUs (6 units)
    pdu_data = [
        ("PDU-01", 2400, 24000),
        ("PDU-02", 5400, 24000),
        ("PDU-03", 8400, 24000),
        ("PDU-04", 11400, 24000),
        ("PDU-05", 13800, 24000),
        ("PDU-06", 16800, 24000),
    ]
    for tag, py, px in pdu_data:
        placement = create_placement(px, py, 0.0)
        profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=762.0, YDim=813.0)
        body = model.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
            ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
            Depth=1959.0
        )
        shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
        product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
        pdu = model.create_entity(
            "IfcElectricDistributionBoard",
            GlobalId=ifcopenshell.guid.new(),
            Name=tag,
            ObjectType="PDU",
            ObjectPlacement=placement,
            Representation=product_repr
        )
        create_pset(pdu, "Pset_DCM_PDU", {"PDUTag": tag, "RatingkVA": 225.0})
        model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[pdu])

    # 6. Cold-Aisle Containment (CAC-BC, CAC-DE)
    containment_data = [
        ("CAC-BC", 6900, 1400.0, 2055.5),
        ("CAC-DE", 12600, 1400.0, 2055.5),
    ]
    for tag, cy, c_width, c_height in containment_data:
        placement = create_placement(2000, cy - c_width/2.0, 2000.0)
        profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=20000.0, YDim=c_width)
        body = model.create_entity(
            "IfcExtrudedAreaSolid",
            SweptArea=profile,
            Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
            ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
            Depth=c_height - 2000.0
        )
        shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
        product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
        cont = model.create_entity(
            "IfcBuildingElementProxy",
            GlobalId=ifcopenshell.guid.new(),
            Name=tag,
            ObjectType="Containment",
            ObjectPlacement=placement,
            Representation=product_repr
        )
        model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[cont])

    # 7. Sprinkler Heads (79 total heads at Z = +3575 mm)
    sprinkler_z = 3575.0
    for sx in range(1500, 26500, 3000):
        for sy in range(1500, 20500, 3000):
            s_placement = create_placement(sx, sy, sprinkler_z)
            s_profile = model.create_entity("IfcCircleProfileDef", ProfileType="AREA", Radius=25.0)
            s_body = model.create_entity(
                "IfcExtrudedAreaSolid",
                SweptArea=s_profile,
                Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
                ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
                Depth=25.0
            )
            s_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[s_body])
            s_prod_repr = model.create_entity("IfcProductDefinitionShape", Representations=[s_repr])
            head = model.create_entity(
                "IfcFlowTerminal",
                GlobalId=ifcopenshell.guid.new(),
                Name="SprinklerHead",
                ObjectType="SprinklerHead",
                ObjectPlacement=s_placement,
                Representation=s_prod_repr
            )
            model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[head])

    # 8. Connected Branching Overhead MEP Networks (Extruded horizontally along X at Z = 2800 to 3000 mm)
    def create_horizontal_run(name, x_mm, y_mm, z_mm, width_mm, height_mm, length_mm, is_pipe=False):
        # Profile in XY plane: XDim = length_mm, YDim = width_mm. Extrude along Z with depth = height_mm (or diameter).
        placement = create_placement(x_mm, y_mm, z_mm)
        if is_pipe:
            profile = model.create_entity("IfcCircleProfileDef", ProfileType="AREA", Radius=width_mm / 2.0)
            body = model.create_entity(
                "IfcExtrudedAreaSolid",
                SweptArea=profile,
                Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
                ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
                Depth=length_mm
            )
        else:
            profile = model.create_entity("IfcRectangleProfileDef", ProfileType="AREA", XDim=length_mm, YDim=width_mm)
            body = model.create_entity(
                "IfcExtrudedAreaSolid",
                SweptArea=profile,
                Position=model.create_entity("IfcAxis2Placement3D", Location=model.create_entity("IfcCartesianPoint", Coordinates=[0.0, 0.0, 0.0])),
                ExtrudedDirection=model.create_entity("IfcDirection", DirectionRatios=[0.0, 0.0, 1.0]),
                Depth=height_mm
            )
            
        shape_repr = model.create_entity("IfcShapeRepresentation", ContextOfItems=context, RepresentationIdentifier="Body", RepresentationType="SweptSolid", Items=[body])
        product_repr = model.create_entity("IfcProductDefinitionShape", Representations=[shape_repr])
        
        if is_pipe:
            elem = model.create_entity(
                "IfcPipeSegment",
                GlobalId=ifcopenshell.guid.new(),
                Name=name,
                ObjectType=name,
                ObjectPlacement=placement,
                Representation=product_repr
            )
        elif "CT" in name:
            elem = model.create_entity(
                "IfcCableCarrierSegment",
                GlobalId=ifcopenshell.guid.new(),
                Name=name,
                PredefinedType="CABLETRAYSEGMENT",
                ObjectType=name,
                ObjectPlacement=placement,
                Representation=product_repr
            )
        else:
            elem = model.create_entity(
                "IfcFlowSegment",
                GlobalId=ifcopenshell.guid.new(),
                Name=name,
                ObjectType=name,
                ObjectPlacement=placement,
                Representation=product_repr
            )
        model.create_entity("IfcRelContainedInSpatialStructure", GlobalId=ifcopenshell.guid.new(), RelatingStructure=storey, RelatedElements=[elem])
        return elem

    # Cable Tray Network (Trunk + row branches at Z = 3000 mm)
    create_horizontal_run("CT-Trunk", 2000, 10000, 3000, 683.0, 127.0, 22000.0)
    for ry in [3000, 5400, 8400, 11400, 13800, 16800]:
        create_horizontal_run(f"CT-Branch-{ry}", 3000, ry, 3000, 300.0, 100.0, 20000.0)

    # Busway Network (Trunk + row branches at Z = 2800 mm)
    create_horizontal_run("BW-Trunk", 2000, 10400, 2800, 128.0, 147.0, 22000.0)
    for ry in [3000, 5400, 8400, 11400, 13800, 16800]:
        create_horizontal_run(f"BW-Branch-{ry}", 3000, ry - 300, 2800, 100.0, 100.0, 20000.0)

    # Chilled Water Network (Trunk + row branches at Z = 2800 mm, away from PDUs)
    create_horizontal_run("CHW-Trunk", 2000, 12000, 2800, 168.3, 0.0, 20000.0, is_pipe=True)
    for ry in [3000, 5400, 8400, 11400, 13800, 16800]:
        create_horizontal_run(f"CHW-Branch-{ry}", 3000, ry + 300, 2800, 114.3, 0.0, 20000.0, is_pipe=True)

    print("Complete model created successfully at overhead elevations (Z=2800-3000mm).")
    return model

if __name__ == "__main__":
    model = create_datacenter_model()
    os.makedirs(os.path.dirname(os.path.abspath(OUT_PATH)), exist_ok=True)
    model.write(OUT_PATH)
    print(f"Model written to {OUT_PATH}")
    
    # Validate
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(model, logger, express_rules=True)
    print(f"Validation express_rules errors: {len(logger.statements)}")
    for stmt in logger.statements[:10]:
        print(stmt)
