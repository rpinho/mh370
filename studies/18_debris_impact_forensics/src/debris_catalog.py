"""Official MH370 debris forensic inventory and historical jet water-impact comparator database.

Primary official MH370 sources:
- ATSB (2 Nov 2016): MH370 - Search and debris examination update (AE-2014-054).
- ATSB (3 Oct 2017): The Operational Search for MH370, Final Report (AE-2014-054).
- BEA / DGA-TA (Toulouse, 2015-2016): Technical Examination Report on Item 1 (Right Flaperon),
  published as Appendix 1.12A-2 of Malaysian Safety Investigation Report MH370/01/2018.
- Malaysian ICAO Annex 13 Safety Investigation Team (2 Jul 2018): Safety Investigation Report
  MH370/01/2018, Section 1.12 (Wreckage and Impact Information).

Comparator jet water-impact sources:
- NTSB AAR-10/03 (US Airways 1549), NTSB AAR-71/08 (ALM 980), NTSC (Garuda 421),
  ASN/Soviet AAR (Aeroflot Neva 1963), NTSB AAR-69/05 (JAL 2),
  Ethiopian CAA (ET 961), NTSC KNKT.13.04.09.04 (Lion Air 904), PNG AIC (Air Niugini 73),
  TSB A98H0003 (Swissair 111), NTSB AAB-02/01 (EgyptAir 990), BEA Final Report (AF 447),
  NTSC (SilkAir 185), KNKT.18.10.35.04 (Lion Air 610), ECAA/BEA (Flash Airlines 604).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass(frozen=True)
class DebrisItem:
    item_id: str
    component: str
    location: str
    recovery_date: str
    certainty: Literal["confirmed", "almost_certain", "highly_likely"]
    zone: Literal["wing_control_surface", "empennage", "engine_nacelle", "cabin_interior", "fuselage_fairing"]
    forensic_channel: Literal["E1_flap_position", "E2_cabin_fragmentation", "E3_flaperon_failure", "supporting_structural"]
    primary_source: str
    key_forensic_finding: str


# Strictly limited to officially adjudicated items in ATSB (2016/2017) & MH370/01/2018.
# Post-2018 unverified finds (e.g. 2022 Madagascar main landing gear trunnion door) are excluded
# from the primary likelihood and documented separately in the sensitivity notes.
OFFICIAL_MH370_DEBRIS: tuple[DebrisItem, ...] = (
    DebrisItem(
        item_id="Item 1",
        component="Right wing flaperon (~2.0 m x 1.0 m composite honeycomb)",
        location="Saint-André, Réunion Island",
        recovery_date="2015-07-29",
        certainty="confirmed",
        zone="wing_control_surface",
        forensic_channel="E3_flaperon_failure",
        primary_source="BEA/DGA-TA Appendix 1.12A-2 (MH370/01/2018)",
        key_forensic_finding=(
            "Both inboard and outboard hinge fittings fractured cleanly at leading-edge and lower-surface "
            "locations; serrated progressive trailing-edge delamination/fracture; major upper-surface crack; "
            "localized dents on relatively intact leading edge; absence of uniform lower-surface ditching crush. "
            "DGA-TA noted likely deflected water entry while acknowledging Boeing FEM limitations."
        ),
    ),
    DebrisItem(
        item_id="Item 20 (ATSB Part 5)",
        component="Right outboard flap (inboard section + seal pan housing)",
        location="Kojani / Pemba Island, Tanzania",
        recovery_date="2016-06-20",
        certainty="confirmed",
        zone="wing_control_surface",
        forensic_channel="E1_flap_position",
        primary_source="ATSB Debris Update (2 Nov 2016); ATSB Final Report (2017); MH370/01/2018",
        key_forensic_finding=(
            "Definitive witness marks, indentations, and localized fractures on two internal aluminum stiffeners "
            "inside the seal pan cavity match the auxiliary support track geometry ONLY when fully inserted — "
            "proving the right outboard flap was FULLY RETRACTED (0 deg, stowed against wing) at breakup."
        ),
    ),
    DebrisItem(
        item_id="Item 8",
        component="Left outboard flap (trailing-edge section)",
        location="Île aux Cerfs, Mauritius",
        recovery_date="2016-05-10",
        certainty="confirmed",
        zone="wing_control_surface",
        forensic_channel="E1_flap_position",
        primary_source="ATSB Final Report (2017); MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Positively matched to 9M-MRO via part/build numbers; fractured trailing-edge segment "
            "consistent with high-energy wing breakup without deployed-flap lower-skin scooping."
        ),
    ),
    DebrisItem(
        item_id="Item 3",
        component="Right horizontal stabilizer panel ('NO STEP' stencil)",
        location="Vilankulo, Mozambique",
        recovery_date="2016-02-27",
        certainty="almost_certain",
        zone="empennage",
        forensic_channel="supporting_structural",
        primary_source="ATSB (Mar 2016); MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Triangular composite honeycomb skin from right tailplane with MAS-specific 'NO STEP' stencil; "
            "high-energy empennage skin separation."
        ),
    ),
    DebrisItem(
        item_id="Item 2",
        component="Right flap track fairing (No. 7)",
        location="Morrumbene, Mozambique",
        recovery_date="2015-12-27",
        certainty="almost_certain",
        zone="fuselage_fairing",
        forensic_channel="supporting_structural",
        primary_source="ATSB (Mar 2016); MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Composite fairing from underwing flap track assembly torn free during high-energy wing breakup."
        ),
    ),
    DebrisItem(
        item_id="Item 4",
        component="Engine cowling segment (Rolls-Royce Trent 892 stencil)",
        location="Mossel Bay, South Africa",
        recovery_date="2016-03-21",
        certainty="almost_certain",
        zone="engine_nacelle",
        forensic_channel="supporting_structural",
        primary_source="ATSB (May 2016); MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Partial Rolls-Royce Trent 892 engine inlet/fan cowling panel matching MAS maintenance stencil."
        ),
    ),
    DebrisItem(
        item_id="Item 5",
        component="Cabin interior Door R1 stowage closet panel",
        location="Rodrigues Island, Mauritius",
        recovery_date="2016-03-30",
        certainty="almost_certain",
        zone="cabin_interior",
        forensic_channel="E2_cabin_fragmentation",
        primary_source="ATSB (May 2016); MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Interior passenger-cabin laminate/honeycomb partition from Door R1 stowage closet. "
            "Liberation of interior cabin bulkheads requires catastrophic rupture of the pressure hull at surface/breakup."
        ),
    ),
    DebrisItem(
        item_id="Item 6",
        component="Right engine fan cowling / flap support fairing panel",
        location="Mozambique / South Africa coast",
        recovery_date="2016-04-22",
        certainty="almost_certain",
        zone="engine_nacelle",
        forensic_channel="supporting_structural",
        primary_source="MH370/01/2018 Sec. 1.12",
        key_forensic_finding=(
            "Composite nacelle/fairing panel fractured during violent hydrodynamic impact."
        ),
    ),
    DebrisItem(
        item_id="Item 11",
        component="Cabin interior seatback IFE monitor bezel / trim panel",
        location="Sainte Marie, Madagascar",
        recovery_date="2016-06-06",
        certainty="highly_likely",
        zone="cabin_interior",
        forensic_channel="E2_cabin_fragmentation",
        primary_source="MH370/01/2018 Appendix 1.12I",
        key_forensic_finding=(
            "Interior passenger-cabin in-flight entertainment (IFE) monitor housing/trim fragment; "
            "reinforces violent fuselage cabin disintegration inconsistent with intact ditching."
        ),
    ),
)


@dataclass(frozen=True)
class HistoricalWaterImpactCase:
    case_id: str
    flight: str
    year: int
    aircraft: str
    regime: Literal["H2a_controlled_ditching", "H2b_unconfigured_ditching", "H1_high_speed_impact"]
    impact_speed_kt: float
    descent_rate_fpm: float  # negative = downward
    flaps_retracted_0deg: bool
    cabin_interior_fragmentation: bool
    control_surface_high_energy_shear: bool
    fuselage_outcome: str
    official_report: str


HISTORICAL_WATER_IMPACTS: tuple[HistoricalWaterImpactCase, ...] = (
    # --- H2a: Controlled Ditching (Intact / Mostly Intact Fuselage) ---
    HistoricalWaterImpactCase(
        case_id="US1549",
        flight="US Airways Flight 1549",
        year=2009,
        aircraft="Airbus A320-214",
        regime="H2a_controlled_ditching",
        impact_speed_kt=130.0,
        descent_rate_fpm=-780.0,
        flaps_retracted_0deg=False,  # Flaps 2
        cabin_interior_fragmentation=False,
        control_surface_high_energy_shear=False,
        fuselage_outcome="Intact hull (lower aft belly breach only); 155/155 survived; zero interior shards liberated",
        official_report="NTSB AAR-10/03",
    ),
    HistoricalWaterImpactCase(
        case_id="ALM980",
        flight="ALM Flight 980",
        year=1970,
        aircraft="McDonnell Douglas DC-9-33CF",
        regime="H2a_controlled_ditching",
        impact_speed_kt=125.0,
        descent_rate_fpm=-600.0,
        flaps_retracted_0deg=False,  # Flaps deployed for ditching
        cabin_interior_fragmentation=False,
        control_surface_high_energy_shear=False,
        fuselage_outcome="Intact fuselage floated ~10 min before sinking in deep water",
        official_report="NTSB AAR-71/08",
    ),
    HistoricalWaterImpactCase(
        case_id="GA421",
        flight="Garuda Indonesia Flight 421",
        year=2002,
        aircraft="Boeing 737-300",
        regime="H2a_controlled_ditching",
        impact_speed_kt=135.0,
        descent_rate_fpm=-700.0,
        flaps_retracted_0deg=False,  # Flaps deployed
        cabin_interior_fragmentation=False,
        control_surface_high_energy_shear=False,
        fuselage_outcome="Intact fuselage in Bengawan Solo River; 59/60 survived",
        official_report="NTSC Indonesia Final Report",
    ),
    HistoricalWaterImpactCase(
        case_id="SU_NEVA63",
        flight="Aeroflot Neva River Ditching",
        year=1963,
        aircraft="Tupolev Tu-124",
        regime="H2a_controlled_ditching",
        impact_speed_kt=130.0,
        descent_rate_fpm=-650.0,
        flaps_retracted_0deg=False,  # Flaps deployed
        cabin_interior_fragmentation=False,
        control_surface_high_energy_shear=False,
        fuselage_outcome="Intact fuselage floated and towed to riverbank; 52/52 survived",
        official_report="Soviet Civil Aviation Investigation (1963)",
    ),
    HistoricalWaterImpactCase(
        case_id="JAL002",
        flight="Japan Air Lines Flight 2",
        year=1968,
        aircraft="Douglas DC-8-62",
        regime="H2a_controlled_ditching",
        impact_speed_kt=140.0,
        descent_rate_fpm=-600.0,
        flaps_retracted_0deg=False,  # Landing flaps deployed
        cabin_interior_fragmentation=False,
        control_surface_high_energy_shear=False,
        fuselage_outcome="Intact hull in San Francisco Bay; 107/107 survived; aircraft repaired",
        official_report="NTSB AAR-69/05",
    ),
    # --- H2b: Uncontrolled / Failed-Configuration Ditching Attempt ---
    HistoricalWaterImpactCase(
        case_id="ET961",
        flight="Ethiopian Airlines Flight 961",
        year=1996,
        aircraft="Boeing 767-260ER",
        regime="H2b_unconfigured_ditching",
        impact_speed_kt=175.0,
        descent_rate_fpm=-1500.0,
        flaps_retracted_0deg=True,  # Dual flameout, flaps retracted, 10 deg left bank
        cabin_interior_fragmentation=True,  # Wingtip catch broke fuselage into 3-4 major sections
        control_surface_high_energy_shear=False,  # Sub-flutter 175 kt; wingtip shear rather than transonic flutter
        fuselage_outcome="Left wingtip/engine catch at 10 deg bank broke hull into 3-4 large sections; 50/175 survived",
        official_report="Ethiopian CAA Final Report (1998)",
    ),
    HistoricalWaterImpactCase(
        case_id="JT904",
        flight="Lion Air Flight 904",
        year=2013,
        aircraft="Boeing 737-800",
        regime="H2b_unconfigured_ditching",
        impact_speed_kt=145.0,
        descent_rate_fpm=-1200.0,
        flaps_retracted_0deg=False,  # Flaps 40
        cabin_interior_fragmentation=False,  # Hull fractured cleanly in two aft of wing; cabin interior intact
        control_surface_high_energy_shear=False,
        fuselage_outcome="Fuselage split into two major sections; 108/108 survived",
        official_report="NTSC KNKT.13.04.09.04",
    ),
    HistoricalWaterImpactCase(
        case_id="PX073",
        flight="Air Niugini Flight 73",
        year=2018,
        aircraft="Boeing 737-800",
        regime="H2b_unconfigured_ditching",
        impact_speed_kt=155.0,
        descent_rate_fpm=-1400.0,
        flaps_retracted_0deg=False,  # Flaps 40
        cabin_interior_fragmentation=False,  # Hull breached aft but remained in one piece
        control_surface_high_energy_shear=False,
        fuselage_outcome="Single-piece hull settled in lagoon; 46/47 survived",
        official_report="PNG AIC 18-1001",
    ),
    # --- H1: High-Speed Steep Dive / High-Energy Uncontrolled Water Impact ---
    HistoricalWaterImpactCase(
        case_id="SR111",
        flight="Swissair Flight 111",
        year=1998,
        aircraft="McDonnell Douglas MD-11",
        regime="H1_high_speed_impact",
        impact_speed_kt=300.0,
        descent_rate_fpm=-15000.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="Catastrophic pulverization (>2 million fragments); 20 deg nose-down, >60 deg right bank",
        official_report="TSB Canada A98H0003",
    ),
    HistoricalWaterImpactCase(
        case_id="MS990",
        flight="EgyptAir Flight 990",
        year=1999,
        aircraft="Boeing 767-366ER",
        regime="H1_high_speed_impact",
        impact_speed_kt=450.0,
        descent_rate_fpm=-25000.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="Total high-energy disintegration into two dense debris fields",
        official_report="NTSB AAB-02/01",
    ),
    HistoricalWaterImpactCase(
        case_id="AF447",
        flight="Air France Flight 447",
        year=2009,
        aircraft="Airbus A330-203",
        regime="H1_high_speed_impact",
        impact_speed_kt=152.0,  # total airspeed (~107 kt horizontal + 108 kt vertical)
        descent_rate_fpm=-10900.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="Instantaneous catastrophic hull breakup; vertical stabilizer and cabin interior panels floated",
        official_report="BEA Final Report (2012)",
    ),
    HistoricalWaterImpactCase(
        case_id="MI185",
        flight="SilkAir Flight 185",
        year=1997,
        aircraft="Boeing 737-36N",
        regime="H1_high_speed_impact",
        impact_speed_kt=500.0,
        descent_rate_fpm=-30000.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="Transonic/supersonic steep dive; total pulverization and in-flight tail separation",
        official_report="NTSC Indonesia / NTSB",
    ),
    HistoricalWaterImpactCase(
        case_id="JT610",
        flight="Lion Air Flight 610",
        year=2018,
        aircraft="Boeing 737 MAX 8",
        regime="H1_high_speed_impact",
        impact_speed_kt=390.0,
        descent_rate_fpm=-22000.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="High-speed nose-down ocean impact; total fragmentation into small shards",
        official_report="KNKT.18.10.35.04",
    ),
    HistoricalWaterImpactCase(
        case_id="FSH604",
        flight="Flash Airlines Flight 604",
        year=2004,
        aircraft="Boeing 737-3Q8",
        regime="H1_high_speed_impact",
        impact_speed_kt=416.0,
        descent_rate_fpm=-24000.0,
        flaps_retracted_0deg=True,
        cabin_interior_fragmentation=True,
        control_surface_high_energy_shear=True,
        fuselage_outcome="Steep right spiral dive into Red Sea; total fragmentation",
        official_report="ECAA / BEA Final Report (2006)",
    ),
)
