"""Register the supported proof queries at the verifier boundary."""

from pathlib import Path

from spatial_benchmark.dataset.cases.case_018_entryway_mirror.case import (
    QUERY as ENTRYWAY,
)
from spatial_benchmark.dataset.cases.case_039_workbench_fit.case import (
    QUERY as CLEARANCE,
)
from spatial_benchmark.dataset.cases.case_039_workbench_fit import case as fit
from spatial_benchmark.dataset.cases.case_039_workbench_fit.verification import (
    clearance,
    options as clearance_options,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror import case as entryway
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.verification import (
    options as entryway_options,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.verification import (
    proof,
    source,
)
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.verification.recipe import (
    recipe as gallery_recipe,
)
from spatial_benchmark.dataset.cases.case_005_service_corridor import case as corridor
from spatial_benchmark.dataset.cases.case_005_service_corridor.verification import (
    recipe as corridor_recipe,
)
from spatial_benchmark.dataset.cases.archives.archived_case_001_refill_cabinet.verification import (
    recipe as refill_recipe,
)
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.verification.recipe import (
    RECIPE as GREENHOUSE,
)
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.verification.recipe import (
    RECIPE as SHADOW,
)
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.verification.recipe import (
    RECIPE as HOIST,
)
from spatial_benchmark.dataset.cases.archives.archived_case_002_canopy_ridge.verification.recipe import (
    RECIPE as CANOPY,
)
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.verification.recipe import (
    RECIPE as GRAVITY,
)
from spatial_benchmark.dataset.cases.case_015_scenery_rack.verification.recipe import (
    RECIPE as SCENERY,
)
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.verification.recipe import (
    RECIPE as SCREEN,
)
from spatial_benchmark.dataset.cases.case_012_stage_lighting.verification.recipe import (
    RECIPE as LIGHTING,
)
from spatial_benchmark.dataset.cases.case_029_partition_transfer.verification.recipe import (
    RECIPE as PARTITION,
)
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.verification.recipe import (
    RECIPE as SIGN_TRAY,
)
from spatial_benchmark.dataset.cases.case_011_instrument_routes.verification.recipe import (
    RECIPE as INSTRUMENTS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_006_water_transfer_bench.verification.recipe import (
    RECIPE as WATER_BENCH,
)
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.verification.recipe import (
    RECIPE as PLINTH,
)
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.verification.recipe import (
    RECIPE as PARK,
)
from spatial_benchmark.dataset.cases.case_021_library_sorter.verification.recipe import (
    RECIPE as SORTER,
)
from spatial_benchmark.dataset.cases.case_016_arcade_tile.verification.recipe import (
    RECIPE as ARCADE,
)
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.verification.recipe import (
    RECIPE as GANTRY,
)
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.verification.recipe import (
    RECIPE as MIRRORS,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.verification.recipe import (
    RECIPE as RACK,
)
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.verification.recipe import (
    RECIPE as BAKERY,
)
from spatial_benchmark.dataset.cases.case_002_service_linkage.verification.recipe import (
    RECIPE as LINKAGE,
)
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.verification.recipe import (
    RECIPE as GARDEN,
)
from spatial_benchmark.dataset.cases.case_031_gallery_casing.verification.recipe import (
    RECIPE as CASING,
)
from spatial_benchmark.dataset.cases.archives.archived_case_003_listening_desk.verification.recipe import (
    RECIPE as LISTENING,
)
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.verification.recipe import (
    RECIPE as RAIL,
)
from spatial_benchmark.dataset.cases.case_007_watering_wand.verification.recipe import (
    RECIPE as WATERING,
)
from spatial_benchmark.dataset.cases.case_028_reed_patio.verification.recipe import (
    RECIPE as PATIO,
)
from spatial_benchmark.dataset.cases.case_008_arts_center.verification.recipe import (
    RECIPE as ARTS_CENTER,
)
from spatial_benchmark.dataset.cases.case_017_reading_room.verification.recipe import (
    RECIPE as READING,
)
from spatial_benchmark.dataset.cases.case_038_patio_cord.verification.recipe import (
    RECIPE as PATIO_CORD,
)
from spatial_benchmark.dataset.cases.case_022_rainwater_court.verification.recipe import (
    RECIPE as RAINWATER,
)
from spatial_benchmark.dataset.cases.case_036_pond_grating.verification.recipe import (
    RECIPE as POND,
)
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.verification.recipe import (
    RECIPE as EXHIBITION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_004_board_guide.verification.recipe import (
    RECIPE as BOARD_GUIDE,
)
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.verification.recipe import (
    RECIPE as RAIN_GARDEN,
)
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.verification.recipe import (
    RECIPE as GUEST_QUILT,
)
from spatial_benchmark.dataset.cases.case_033_potting_stand.verification.recipe import (
    RECIPE as POTTING_STAND,
)
from spatial_benchmark.dataset.cases.case_024_print_jig.verification.recipe import (
    RECIPE as PRINT_JIG,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.verification.recipe import (
    RECIPE as WILDLIFE_HIDE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_005_bench_sweeper.verification.recipe import (
    RECIPE as BENCH_SWEEPER,
)
from spatial_benchmark.dataset.cases.case_032_planter_dip.verification.recipe import (
    RECIPE as PLANTER_DIP,
)
from spatial_benchmark.dataset.cases.case_040_calibration_cassette.verification.recipe import (
    RECIPE as CALIBRATION_CASSETTE,
)
from spatial_benchmark.dataset.cases.case_041_contact_die.verification.recipe import (
    RECIPE as CONTACT_DIE,
)
from spatial_benchmark.dataset.cases.case_042_hoop_display.verification.recipe import (
    RECIPE as HOOP_DISPLAY,
)
from spatial_benchmark.dataset.cases.case_043_resin_sections.verification.recipe import (
    RECIPE as RESIN_SECTIONS,
)
from spatial_benchmark.dataset.cases.case_044_arc_layout_trolley.verification.recipe import (
    RECIPE as ARC_TROLLEY,
)
from spatial_benchmark.dataset.cases.case_045_prism_cradle.verification.recipe import (
    RECIPE as PRISM_CRADLE,
)
from spatial_benchmark.dataset.cases.case_046_pavilion_survey_frames.verification.recipe import (
    RECIPE as PAVILION_SURVEY,
)
from spatial_benchmark.dataset.cases.case_048_mooring_pull.verification.recipe import (
    RECIPE as MOORING_PULL,
)
from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.verification.recipe import (
    RECIPE as TIDE_MARK_TROUGH,
)
from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.verification.recipe import (
    RECIPE as PIER_SURFACE_TAPE,
)
from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.verification.recipe import (
    RECIPE as SCREW_LIFT_TABS,
)
from spatial_benchmark.dataset.cases.case_052_stage_sightbank.verification.recipe import (
    RECIPE as STAGE_SIGHTBANK,
)
from spatial_benchmark.dataset.cases.case_051_mill_rail_turns.verification.recipe import (
    RECIPE as MILL_RAIL_TURNS,
)
from spatial_benchmark.dataset.cases.case_053_shrink_print.verification.recipe import (
    RECIPE as SHRINK_PRINT,
)
from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.verification.recipe import (
    RECIPE as PATTERN_STAND_BALANCE,
)
from spatial_benchmark.dataset.cases.case_054_conservation_cradle.verification.recipe import (
    RECIPE as CONSERVATION_CRADLE,
)
from spatial_benchmark.dataset.cases.case_056_ribbon_edge.verification.recipe import (
    RECIPE as RIBBON_EDGE,
)
from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.verification.recipe import (
    RECIPE as RAVINE_MARKER_BED,
)
from spatial_benchmark.dataset.cases.case_058_transom_grilles.verification.recipe import (
    RECIPE as TRANSOM_GRILLES,
)
from spatial_benchmark.dataset.cases.case_059_overspray_order.verification.recipe import (
    RECIPE as OVERSPRAY_ORDER,
)
from spatial_benchmark.dataset.cases.case_060_headland_approach.verification.recipe import (
    RECIPE as HEADLAND_APPROACH,
)
from spatial_benchmark.dataset.cases.case_061_ceramic_sign_refit.verification.recipe import (
    RECIPE as CERAMIC_SIGN_REFIT,
)
from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.verification.recipe import (
    RECIPE as MARKET_CANOPY_HUBS,
)
from spatial_benchmark.dataset.cases.case_063_beacon_phase_exhibit.verification.recipe import (
    RECIPE as BEACON_PHASE_EXHIBIT,
)
from spatial_benchmark.dataset.cases.case_064_specimen_hood.verification.recipe import (
    RECIPE as SPECIMEN_HOOD,
)
from spatial_benchmark.dataset.cases.case_065_stoneyard_stopboards.verification.recipe import (
    RECIPE as STONEYARD_STOPBOARDS,
)
from spatial_benchmark.dataset.cases.case_067_tender_cord_routes.verification.recipe import (
    RECIPE as TENDER_CORDS,
)
from spatial_benchmark.dataset.cases.case_068_terrace_taper_roller.verification.recipe import (
    RECIPE as TERRACE_TAPER_ROLLER,
)
from spatial_benchmark.dataset.cases.case_069_nursery_shade_fraction.verification.recipe import (
    RECIPE as NURSERY_SHADE_FRACTION,
)
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_070_laundry_door_swing.verification.recipe import (
    RECIPE as LAUNDRY_DOOR_SWING,
)
from spatial_benchmark.dataset.cases.case_071_ginkgo_trellis.verification.recipe import (
    RECIPE as GINKGO_TRELLIS,
)
from spatial_benchmark.dataset.cases.case_072_library_bay_lids.verification.recipe import (
    RECIPE as LIBRARY_BAY_LIDS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_024_under_sink_drip.verification.recipe import (
    RECIPE as UNDER_SINK_DRIP,
)
from spatial_benchmark.dataset.cases.case_073_river_boardwalk.verification.recipe import (
    RECIPE as RIVER_BOARDWALK,
)
from spatial_benchmark.dataset.cases.case_074_print_shop_cart.verification.recipe import (
    RECIPE as PRINT_SHOP_CART,
)
from spatial_benchmark.dataset.cases.archives.archived_case_025_cabinet_chase_cord.verification.recipe import (
    RECIPE as CABINET_CHASE_CORD,
)
from spatial_benchmark.dataset.cases.case_075_cafe_square_rail.verification.recipe import (
    RECIPE as CAFE_SQUARE_RAIL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_020_cafe_dish_stack.verification.recipe import (
    RECIPE as CAFE_DISH_STACK,
)
from spatial_benchmark.dataset.cases.archives.archived_case_027_garden_footboard.verification.recipe import (
    RECIPE as GARDEN_FOOTBOARD,
)
from spatial_benchmark.dataset.cases.case_076_bicycle_court_pennant.verification.recipe import (
    RECIPE as BICYCLE_COURT_PENNANT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_028_asymmetric_market_roof.verification.recipe import (
    RECIPE as ASYMMETRIC_MARKET_ROOF,
)
from spatial_benchmark.dataset.cases.archives.archived_case_029_swivel_drying_rack.verification.recipe import (
    RECIPE as SWIVEL_DRYING_RACK,
)
from spatial_benchmark.dataset.cases.case_077_market_contact_chain.verification.recipe import (
    RECIPE as MARKET_CONTACT_CHAIN,
)
from spatial_benchmark.dataset.cases.archives.archived_case_030_folded_railway.verification.recipe import (
    RECIPE as FOLDED_RAILWAY,
)
from spatial_benchmark.dataset.cases.archives.archived_case_031_coffee_riser.verification.recipe import (
    RECIPE as COFFEE_RISER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_032_yard_cradle.verification.recipe import (
    RECIPE as YARD_CRADLE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_033_potting_table_mats.verification.recipe import (
    RECIPE as POTTING_TABLE_MATS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_034_awning_shade_chains.verification.recipe import (
    RECIPE as AWNING_SHADE_CHAINS,
)
from spatial_benchmark.dataset.cases.case_078_park_camera_obscura.verification.recipe import (
    RECIPE as PARK_CAMERA_OBSCURA,
)
from spatial_benchmark.dataset.cases.archives.archived_case_014_keyhole_shelves.verification.recipe import (
    RECIPE as KEYHOLE_SHELVES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_035_stockroom_divider.verification.recipe import (
    RECIPE as STOCKROOM_DIVIDER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_036_arcade_fountain.verification.recipe import (
    RECIPE as ARCADE_FOUNTAIN,
)
from spatial_benchmark.dataset.cases.archives.archived_case_037_garden_walk_ascent.verification.recipe import (
    RECIPE as GARDEN_WALK_ASCENT,
)
from spatial_benchmark.dataset.cases.case_080_stencil_shadow.verification.recipe import (
    RECIPE as STENCIL_SHADOW,
)
from spatial_benchmark.dataset.cases.case_081_crossing_rail.verification.recipe import (
    RECIPE as CROSSING_RAIL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_038_allotment_bisection.verification.recipe import (
    RECIPE as ALLOTMENT_BISECTION,
)
from spatial_benchmark.dataset.cases.case_082_inspection_rack.verification.recipe import (
    RECIPE as INSPECTION_RACK,
)
from spatial_benchmark.dataset.cases.archives.archived_case_039_sculpture_pointer.verification.recipe import (
    RECIPE as SCULPTURE_POINTER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_040_diagonal_panels.verification.recipe import (
    RECIPE as DIAGONAL_PANELS,
)
from spatial_benchmark.dataset.cases.case_083_moving_light_survey.verification.recipe import (
    RECIPE as MOVING_LIGHT_SURVEY,
)
from spatial_benchmark.dataset.cases.case_084_rotary_mirror_guards.verification.recipe import (
    RECIPE as ROTARY_MIRROR_GUARDS,
)
from spatial_benchmark.dataset.cases.case_090_indexing_shuttle.verification.recipe import (
    RECIPE as INDEXING_SHUTTLE,
)
from spatial_benchmark.dataset.cases.case_097_retention_walk.verification.recipe import (
    RECIPE as RETENTION_WALK,
)
from spatial_benchmark.dataset.cases.archives.archived_case_047_gangway_spans.verification.recipe import (
    RECIPE as GANGWAY_SPANS,
)
from spatial_benchmark.dataset.cases.case_098_cistern_support.verification.recipe import (
    RECIPE as CISTERN_SUPPORT,
)
from spatial_benchmark.dataset.cases.case_086_indexed_sliding_shutter.verification.recipe import (
    RECIPE as INDEXED_SLIDING_SHUTTER,
)
from spatial_benchmark.dataset.cases.case_099_shared_plate.verification.recipe import (
    RECIPE as SHARED_PLATE,
)
from spatial_benchmark.dataset.cases.case_100_quarry_trench.verification.recipe import (
    RECIPE as QUARRY_TRENCH,
)
from spatial_benchmark.dataset.cases.case_101_tile_cushions.verification.recipe import (
    RECIPE as TILE_CUSHIONS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_046_keyed_inspection_flap.verification.recipe import (
    RECIPE as KEYED_INSPECTION_FLAP,
)
from spatial_benchmark.dataset.cases.case_085_strip_light_shutters.verification.recipe import (
    RECIPE as STRIP_LIGHT_SHUTTERS,
)
from spatial_benchmark.dataset.cases.case_091_crescent_wand.verification.recipe import (
    RECIPE as CRESCENT_WAND,
)
from spatial_benchmark.dataset.cases.archives.archived_case_043_inspection_guide_line.verification.recipe import (
    RECIPE as INSPECTION_GUIDE_LINE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_045_offset_guide_tray.verification.recipe import (
    RECIPE as OFFSET_GUIDE_TRAY,
)
from spatial_benchmark.dataset.cases.archives.archived_case_048_rolling_hatch.verification.recipe import (
    RECIPE as ROLLING_HATCH,
)
from spatial_benchmark.dataset.cases.archives.archived_case_049_ramp_grade_limits.verification.recipe import (
    RECIPE as RAMP_GRADE_LIMITS,
)
from spatial_benchmark.dataset.cases.case_087_anamorphic_facade.verification.recipe import (
    RECIPE as ANAMORPHIC_FACADE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_050_walkway_terminal.verification.recipe import (
    RECIPE as WALKWAY_TERMINAL,
)
from spatial_benchmark.dataset.cases.case_102_ballast_support.verification.recipe import (
    RECIPE as BALLAST_SUPPORT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_041_courtyard_echo_baffle.verification.recipe import (
    RECIPE as COURTYARD_ECHO_BAFFLE,
)
from spatial_benchmark.dataset.cases.case_092_suspended_crate.verification.recipe import (
    RECIPE as SUSPENDED_CRATE,
)
from spatial_benchmark.dataset.cases.case_093_compound_wedge_lift.verification.recipe import (
    RECIPE as COMPOUND_WEDGE_LIFT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_044_reset_slide_interlock.verification.recipe import (
    RECIPE as RESET_SLIDE_INTERLOCK,
)
from spatial_benchmark.dataset.cases.case_088_three_plane_relay.verification.recipe import (
    RECIPE as THREE_PLANE_RELAY,
)
from spatial_benchmark.dataset.cases.case_094_three_axis_insertion.verification.recipe import (
    RECIPE as THREE_AXIS_INSERTION,
)
from spatial_benchmark.dataset.cases.case_089_oblique_timed_shutters.verification.recipe import (
    RECIPE as OBLIQUE_TIMED_SHUTTERS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_015_elliptical_drum_frames.verification.recipe import (
    RECIPE as ELLIPTICAL_DRUM_FRAMES,
)
from spatial_benchmark.dataset.cases.case_095_two_link_access_arm.verification.recipe import (
    RECIPE as TWO_LINK_ACCESS_ARM,
)
from spatial_benchmark.dataset.cases.case_096_three_seat_guard.verification.recipe import (
    RECIPE as THREE_SEAT_GUARD,
)
from spatial_benchmark.dataset.cases.case_103_archive_return.verification.recipe import (
    RECIPE as ARCHIVE_RETURN,
)
from spatial_benchmark.dataset.cases.archives.archived_case_051_conservatory_screen.verification.recipe import (
    RECIPE as CONSERVATORY_SCREEN,
)
from spatial_benchmark.dataset.cases.case_104_crate_corner_turn.verification.recipe import (
    RECIPE as CRATE_CORNER_TURN,
)
from spatial_benchmark.dataset.cases.archives.archived_case_052_pendant_sashes.verification.recipe import (
    RECIPE as PENDANT_SASHES,
)
from spatial_benchmark.dataset.cases.case_105_scanner_gallery.verification.recipe import (
    RECIPE as SCANNER_GALLERY,
)
from spatial_benchmark.dataset.cases.case_106_costume_ribbon_mirror.verification.recipe import (
    RECIPE as COSTUME_RIBBON_MIRROR,
)
from spatial_benchmark.dataset.cases.case_107_courtyard_tread_arc.verification.recipe import (
    RECIPE as COURTYARD_TREAD_ARC,
)
from spatial_benchmark.dataset.cases.archives.archived_case_053_mezzanine_taut_cords.verification.recipe import (
    RECIPE as MEZZANINE_TAUT_CORDS,
)
from spatial_benchmark.dataset.cases.case_109_gallery_glimpse_intervals.verification.recipe import (
    RECIPE as GALLERY_GLIMPSE_INTERVALS,
)
from spatial_benchmark.dataset.cases.case_110_off_axis_roof_gutters.verification.recipe import (
    RECIPE as OFF_AXIS_ROOF_GUTTERS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_054_forced_frame_aperture.verification.recipe import (
    RECIPE as FORCED_FRAME_APERTURE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_023_curved_kiosk_stripe.verification.recipe import (
    RECIPE as CURVED_KIOSK_STRIPE,
)
from spatial_benchmark.dataset.cases.case_112_elbow_service_caps.verification.recipe import (
    RECIPE as ELBOW_SERVICE_CAPS,
)
from spatial_benchmark.dataset.cases.case_113_offset_cradle_turnover.verification.recipe import (
    RECIPE as OFFSET_CRADLE_TURNOVER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_055_roller_lift_side_forks.verification.recipe import (
    RECIPE as ROLLER_LIFT_SIDE_FORKS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_056_spur_drive_mask.verification.recipe import (
    RECIPE as SPUR_DRIVE_MASK,
)
from spatial_benchmark.dataset.cases.archives.archived_case_057_reversible_clamp_bridge.verification.recipe import (
    RECIPE as REVERSIBLE_CLAMP_BRIDGE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_058_two_baffle_settler.verification.recipe import (
    RECIPE as TWO_BAFFLE_SETTLER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_059_shelf_locking_rails.verification.recipe import (
    RECIPE as SHELF_LOCKING_RAILS,
)
from spatial_benchmark.dataset.cases.case_114_retractable_shelf_cable.verification.recipe import (
    RECIPE as RETRACTABLE_SHELF_CABLE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_016_folding_support_footprint.verification.recipe import (
    RECIPE as FOLDING_SUPPORT_FOOTPRINT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_061_tilted_inspection_reservoir.verification.recipe import (
    RECIPE as TILTED_INSPECTION_RESERVOIR,
)
from spatial_benchmark.dataset.cases.archives.archived_case_062_two_hinged_covers.verification.recipe import (
    RECIPE as TWO_HINGED_COVERS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_063_reversing_seed_dispenser.verification.recipe import (
    RECIPE as REVERSING_SEED_DISPENSER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_064_complementary_face_blocks.verification.recipe import (
    RECIPE as COMPLEMENTARY_FACE_BLOCKS,
)
from spatial_benchmark.dataset.cases.case_115_drawer_front_catch.verification.recipe import (
    RECIPE as DRAWER_FRONT_CATCH,
)
from spatial_benchmark.dataset.cases.case_116_archive_case_turn_bays.verification.recipe import (
    RECIPE as ARCHIVE_CASE_TURN_BAYS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_065_split_level_ball_return.verification.recipe import (
    RECIPE as SPLIT_LEVEL_BALL_RETURN,
)
from spatial_benchmark.dataset.cases.case_117_two_sided_loading_cut.verification.recipe import (
    RECIPE as TWO_SIDED_LOADING_CUT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_066_roof_stair_cores.verification.recipe import (
    RECIPE as ROOF_STAIR_CORES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_067_lake_shed_guide_rope.verification.recipe import (
    RECIPE as LAKE_SHED_GUIDE_ROPE,
)
from spatial_benchmark.dataset.cases.case_119_three_way_rail_distributor.verification.recipe import (
    RECIPE as THREE_WAY_RAIL_DISTRIBUTOR,
)
from spatial_benchmark.dataset.cases.case_120_stairwell_drop_chutes.verification.recipe import (
    RECIPE as STAIRWELL_DROP_CHUTES,
)
from spatial_benchmark.dataset.cases.case_121_removable_pond_walkway.verification.recipe import (
    RECIPE as REMOVABLE_POND_WALKWAY,
)
from spatial_benchmark.dataset.cases.case_122_footprints_washed_thresholds.verification.recipe import (
    RECIPE as FOOTPRINTS_WASHED_THRESHOLDS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_068_mill_guard_sweep.verification.recipe import (
    RECIPE as MILL_GUARD_SWEEP,
)
from spatial_benchmark.dataset.cases.archives.archived_case_069_garden_reciprocal_gates.verification.recipe import (
    RECIPE as GARDEN_RECIPROCAL_GATES,
)
from spatial_benchmark.dataset.cases.case_124_drafting_trammel.verification.recipe import (
    RECIPE as DRAFTING_TRAMMEL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_070_coupled_crossing_slides.verification.recipe import (
    RECIPE as COUPLED_CROSSING_SLIDES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_071_taut_cord_sweep.verification.recipe import (
    RECIPE as TAUT_CORD_SWEEP,
)
from spatial_benchmark.dataset.cases.archives.archived_case_017_mirror_track_reveal.verification.recipe import (
    RECIPE as MIRROR_TRACK_REVEAL,
)
from spatial_benchmark.dataset.cases.case_126_reed_swing_order.verification.recipe import (
    RECIPE as REED_SWING_ORDER,
)
from spatial_benchmark.dataset.cases.case_127_keyed_lift_collars.verification.recipe import (
    RECIPE as KEYED_LIFT_COLLARS,
)
from spatial_benchmark.dataset.cases.case_128_geared_pullout_trays.verification.recipe import (
    RECIPE as GEARED_PULLOUT_TRAYS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_072_sliding_inspection_slit.verification.recipe import (
    RECIPE as SLIDING_INSPECTION_SLIT,
)
from spatial_benchmark.dataset.cases.case_129_rack_tilt_carriage.verification.recipe import (
    RECIPE as RACK_TILT_CARRIAGE,
)
from spatial_benchmark.dataset.cases.case_130_wash_arm_hose_span.verification.recipe import (
    RECIPE as WASH_ARM_HOSE_SPAN,
)
from spatial_benchmark.dataset.cases.case_131_two_lamp_yard.verification.recipe import (
    RECIPE as TWO_LAMP_YARD,
)
from spatial_benchmark.dataset.cases.archives.archived_case_073_raised_awning_shadow.verification.recipe import (
    RECIPE as RAISED_AWNING_SHADOW,
)
from spatial_benchmark.dataset.cases.case_132_two_masks_light_strip.verification.recipe import (
    RECIPE as TWO_MASKS_LIGHT_STRIP,
)
from spatial_benchmark.dataset.cases.case_133_returning_mirror_beam.verification.recipe import (
    RECIPE as RETURNING_MIRROR_BEAM,
)
from spatial_benchmark.dataset.cases.archives.archived_case_074_parallel_glass_offset.verification.recipe import (
    RECIPE as PARALLEL_GLASS_OFFSET,
)
from spatial_benchmark.dataset.cases.case_134_blocked_window_banners.verification.recipe import (
    RECIPE as BLOCKED_WINDOW_BANNERS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_075_underwater_signal_window.verification.recipe import (
    RECIPE as UNDERWATER_SIGNAL_WINDOW,
)
from spatial_benchmark.dataset.cases.archives.archived_case_076_opposed_shutter_timing.verification.recipe import (
    RECIPE as OPPOSED_SHUTTER_TIMING,
)
from spatial_benchmark.dataset.cases.archives.archived_case_077_apparent_edge_slope.verification.recipe import (
    RECIPE as APPARENT_EDGE_SLOPE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_078_clipped_mirror_bar_width.verification.recipe import (
    RECIPE as CLIPPED_MIRROR_BAR_WIDTH,
)
from spatial_benchmark.dataset.cases.archives.archived_case_079_dual_sight_mirror_gallery.verification.recipe import (
    RECIPE as DUAL_SIGHT_MIRROR_GALLERY,
)
from spatial_benchmark.dataset.cases.case_135_mirror_two_legs_sleeve.verification.recipe import (
    RECIPE as MIRROR_TWO_LEGS_SLEEVE,
)
from spatial_benchmark.dataset.cases.case_136_mirror_window_handoff.verification.recipe import (
    RECIPE as MIRROR_WINDOW_HANDOFF,
)
from spatial_benchmark.dataset.cases.case_137_sloped_window_majority.verification.recipe import (
    RECIPE as SLOPED_WINDOW_MAJORITY,
)
from spatial_benchmark.dataset.cases.archives.archived_case_080_projected_bands_overlap.verification.recipe import (
    RECIPE as PROJECTED_BANDS_OVERLAP,
)
from spatial_benchmark.dataset.cases.case_138_reflected_label_depth_rack.verification.recipe import (
    RECIPE as REFLECTED_LABEL_DEPTH_RACK,
)
from spatial_benchmark.dataset.cases.case_139_opposed_shutter_double_glimpse.verification.recipe import (
    RECIPE as OPPOSED_SHUTTER_DOUBLE_GLIMPSE,
)
from spatial_benchmark.dataset.cases.case_140_perspective_order_excursion.verification.recipe import (
    RECIPE as PERSPECTIVE_ORDER_EXCURSION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_081_finite_corner_mirror_relay.verification.recipe import (
    RECIPE as FINITE_CORNER_MIRROR_RELAY,
)
from spatial_benchmark.dataset.cases.case_141_opposed_refraction_grates.verification.recipe import (
    RECIPE as OPPOSED_REFRACTION_GRATES,
)
from spatial_benchmark.dataset.cases.case_143_double_release_cam_windows.verification.recipe import (
    RECIPE as DOUBLE_RELEASE_CAM_WINDOWS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_082_oblique_scope_panel_aspect.verification.recipe import (
    RECIPE as OBLIQUE_SCOPE_PANEL_ASPECT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_083_capped_spur_garden_circuits.verification.recipe import (
    RECIPE as CAPPED_SPUR_GARDEN_CIRCUITS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_084_lost_motion_flag_order.verification.recipe import (
    RECIPE as LOST_MOTION_FLAG_ORDER,
)
from spatial_benchmark.dataset.cases.case_144_reversible_duct_cassettes.verification.recipe import (
    RECIPE as REVERSIBLE_DUCT_CASSETTES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_085_perspective_display_strips.verification.recipe import (
    RECIPE as PERSPECTIVE_DISPLAY_STRIPS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_086_turning_cover_apertures.verification.recipe import (
    RECIPE as TURNING_COVER_APERTURES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_087_first_blue_single_red_strike.verification.recipe import (
    RECIPE as FIRST_BLUE_SINGLE_RED_STRIKE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_088_staged_spillway_basin_graph.verification.recipe import (
    RECIPE as STAGED_SPILLWAY_BASIN_GRAPH,
)
from spatial_benchmark.dataset.cases.archives.archived_case_007_pinhole_receiver_inversion.verification.recipe import (
    RECIPE as PINHOLE_RECEIVER_INVERSION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_089_full_portrait_finite_reflection.verification.recipe import (
    RECIPE as FULL_PORTRAIT_FINITE_REFLECTION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_090_two_guide_triangulation_portal.verification.recipe import (
    RECIPE as TWO_GUIDE_TRIANGULATION_PORTAL,
)
from spatial_benchmark.dataset.cases.case_145_either_order_finite_reflection.verification.recipe import (
    RECIPE as EITHER_ORDER_FINITE_REFLECTION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_018_joined_occlusion_projection.verification.recipe import (
    RECIPE as JOINED_OCCLUSION_PROJECTION,
)
from spatial_benchmark.dataset.cases.case_148_two_shadow_tips_hidden_post.verification.recipe import (
    RECIPE as TWO_SHADOW_TIPS_HIDDEN_POST,
)
from spatial_benchmark.dataset.cases.case_149_two_ambiguous_channels_and_hood.verification.recipe import (
    RECIPE as TWO_AMBIGUOUS_CHANNELS_AND_HOOD,
)
from spatial_benchmark.dataset.cases.case_150_registered_parallax_order_reversal.verification.recipe import (
    RECIPE as REGISTERED_PARALLAX_ORDER_REVERSAL,
)
from spatial_benchmark.dataset.cases.case_151_oppositely_clipped_mask_shadows.verification.recipe import (
    RECIPE as OPPOSITELY_CLIPPED_MASK_SHADOWS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_091_belt_probe_registration.verification.recipe import (
    RECIPE as BELT_PROBE_REGISTRATION,
)
from spatial_benchmark.dataset.cases.archives.archived_case_092_opposed_tray_release.verification.recipe import (
    RECIPE as OPPOSED_TRAY_RELEASE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_093_roof_over_track_crest.verification.recipe import (
    RECIPE as ROOF_OVER_TRACK_CREST,
)
from spatial_benchmark.dataset.cases.case_152_return_scan_double_exposure.verification.recipe import (
    RECIPE as RETURN_SCAN_DOUBLE_EXPOSURE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_094_dual_cam_exposure_dwell.verification.recipe import (
    RECIPE as DUAL_CAM_EXPOSURE_DWELL,
)
from spatial_benchmark.dataset.cases.case_153_ratchet_slack_second_reach.verification.recipe import (
    RECIPE as RATCHET_SLACK_SECOND_REACH,
)
from spatial_benchmark.dataset.cases.case_154_orthogonal_sled_crossing.verification.recipe import (
    RECIPE as ORTHOGONAL_SLED_CROSSING,
)
from spatial_benchmark.dataset.cases.case_155_reversible_hot_zone_dwell.verification.recipe import (
    RECIPE as REVERSIBLE_HOT_ZONE_DWELL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_019_drive_slot_count_with_lockout.verification.recipe import (
    RECIPE as DRIVE_SLOT_COUNT_WITH_LOCKOUT,
)
from spatial_benchmark.dataset.cases.case_157_crossing_gantry_peak_hazard.verification.recipe import (
    RECIPE as CROSSING_GANTRY_PEAK_HAZARD,
)
from spatial_benchmark.dataset.cases.archives.archived_case_095_tripod_feet_rotated_shelf.verification.recipe import (
    RECIPE as TRIPOD_FEET_ROTATED_SHELF,
)
from spatial_benchmark.dataset.cases.archives.archived_case_096_turned_crate_stepped_doors.verification.recipe import (
    RECIPE as TURNED_CRATE_STEPPED_DOORS,
)
from spatial_benchmark.dataset.cases.case_158_raised_pans_split_spout.verification.recipe import (
    RECIPE as RAISED_PANS_SPLIT_SPOUT,
)
from spatial_benchmark.dataset.cases.case_159_two_level_disjoint_trolley_routes.verification.recipe import (
    RECIPE as TWO_LEVEL_DISJOINT_TROLLEY_ROUTES,
)
from spatial_benchmark.dataset.cases.case_160_ballast_tray_support_and_torque.verification.recipe import (
    RECIPE as BALLAST_TRAY_SUPPORT_AND_TORQUE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_097_keyed_reflected_tower_bearings.verification.recipe import (
    RECIPE as KEYED_REFLECTED_TOWER_BEARINGS,
)
from spatial_benchmark.dataset.cases.case_161_paired_trays_overflow_volume.verification.recipe import (
    RECIPE as PAIRED_TRAYS_OVERFLOW_VOLUME,
)
from spatial_benchmark.dataset.cases.case_162_opposed_headed_transfer_release.verification.recipe import (
    RECIPE as OPPOSED_HEADED_TRANSFER_RELEASE,
)
from spatial_benchmark.dataset.cases.case_163_separated_braces_loading_anchors.verification.recipe import (
    RECIPE as SEPARATED_BRACES_LOADING_ANCHORS,
)
from spatial_benchmark.dataset.cases.case_164_six_slot_transfer_lock_and_lintel.verification.recipe import (
    RECIPE as SIX_SLOT_TRANSFER_LOCK_AND_LINTEL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_098_seated_cassette_tab_slit.verification.recipe import (
    RECIPE as SEATED_CASSETTE_TAB_SLIT,
)
from spatial_benchmark.dataset.cases.case_165_green_stair_rear_exit.verification.recipe import (
    RECIPE as GREEN_STAIR_REAR_EXIT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_099_drawer_stop_shoulder.verification.recipe import (
    RECIPE as DRAWER_STOP_SHOULDER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_100_two_detented_sight_panels.verification.recipe import (
    RECIPE as TWO_DETENTED_SIGHT_PANELS,
)
from spatial_benchmark.dataset.cases.case_166_empty_track_pickup.verification.recipe import (
    RECIPE as EMPTY_TRACK_PICKUP,
)
from spatial_benchmark.dataset.cases.case_167_height_limited_tag_sightings.verification.recipe import (
    RECIPE as HEIGHT_LIMITED_TAG_SIGHTINGS,
)
from spatial_benchmark.dataset.cases.case_168_lamp_pin_calibration_shade.verification.recipe import (
    RECIPE as LAMP_PIN_CALIBRATION_SHADE,
)
from spatial_benchmark.dataset.cases.case_169_blind_cassette_radiographs.verification.recipe import (
    RECIPE as BLIND_CASSETTE_RADIOGRAPHS,
)
from spatial_benchmark.dataset.cases.case_170_hanging_sign_pad_triangles.verification.recipe import (
    RECIPE as HANGING_SIGN_PAD_TRIANGLES,
)
from spatial_benchmark.dataset.cases.case_171_bounded_quarry_layer.verification.recipe import (
    RECIPE as BOUNDED_QUARRY_LAYER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_101_yard_inspection_ports.verification.recipe import (
    RECIPE as YARD_INSPECTION_PORTS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_102_high_shelf_parallax.verification.recipe import (
    RECIPE as HIGH_SHELF_PARALLAX,
)
from spatial_benchmark.dataset.cases.case_172_tangent_floor_rail.verification.recipe import (
    RECIPE as TANGENT_FLOOR_RAIL,
)
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.verification.recipe import (
    RECIPE as STAGE_RETICLE_VISIBLE_WIDTH,
)
from spatial_benchmark.dataset.cases.case_174_loading_cage_cable_limits.verification.recipe import (
    RECIPE as LOADING_CAGE_CABLE_LIMITS,
)
from spatial_benchmark.dataset.cases.case_175_film_gate_episodes.verification.recipe import (
    RECIPE as FILM_GATE_EPISODES,
)
from spatial_benchmark.dataset.cases.case_176_striker_vane_first_hit.verification.recipe import (
    RECIPE as STRIKER_VANE_FIRST_HIT,
)
from spatial_benchmark.dataset.cases.case_177_fork_latch_intersection.verification.recipe import (
    RECIPE as FORK_LATCH_INTERSECTION,
)
from spatial_benchmark.dataset.cases.case_178_double_canopy_gap.verification.recipe import (
    RECIPE as DOUBLE_CANOPY_GAP,
)
from spatial_benchmark.dataset.cases.case_179_counter_gear_first_white.verification.recipe import (
    RECIPE as COUNTER_GEAR_FIRST_WHITE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_103_service_wing_gate_cut.verification.recipe import (
    RECIPE as SERVICE_WING_GATE_CUT,
)
from spatial_benchmark.dataset.cases.case_180_spillboard_return_overpass.verification.recipe import (
    RECIPE as SPILLBOARD_RETURN_OVERPASS,
)
from spatial_benchmark.dataset.cases.case_181_crossed_runner_floor_contacts.verification.recipe import (
    RECIPE as CROSSED_RUNNER_FLOOR_CONTACTS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_104_closed_lift_frame_linkage.verification.recipe import (
    RECIPE as CLOSED_LIFT_FRAME_LINKAGE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_105_roof_stair_closed_trips.verification.recipe import (
    RECIPE as ROOF_STAIR_CLOSED_TRIPS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_106_dock_receiver_shaded_strip.verification.recipe import (
    RECIPE as DOCK_RECEIVER_SHADED_STRIP,
)
from spatial_benchmark.dataset.cases.case_182_nursery_operating_spray_footprint.verification.recipe import (
    RECIPE as NURSERY_OPERATING_SPRAY_FOOTPRINT,
)
from spatial_benchmark.dataset.cases.case_183_immersed_slot_ray_split.verification.recipe import (
    RECIPE as IMMERSED_SLOT_RAY_SPLIT,
)
from spatial_benchmark.dataset.cases.case_184_two_screen_whole_strip_light.verification.recipe import (
    RECIPE as TWO_SCREEN_WHOLE_STRIP_LIGHT,
)
from spatial_benchmark.dataset.cases.archives.archived_case_107_cabinet_brace_quarter_turn.verification.recipe import (
    RECIPE as CABINET_BRACE_QUARTER_TURN,
)
from spatial_benchmark.dataset.cases.case_123_keyed_rotary_carrier.verification.recipe import (
    RECIPE as KEYED_ROTARY_CARRIER,
)
from spatial_benchmark.dataset.cases.case_066_opposed_sleeve_trial_rods.verification.recipe import (
    RECIPE as OPPOSED_SLEEVE_TRIAL_RODS,
)
from spatial_benchmark.dataset.cases.case_118_swept_camera_sign_visibility.verification.recipe import (
    RECIPE as SWEPT_CAMERA_SIGN_VISIBILITY,
)
from spatial_benchmark.dataset.cases.case_108_folded_tank_connected_mats.verification.recipe import (
    RECIPE as FOLDED_TANK_CONNECTED_MATS,
)
from spatial_benchmark.dataset.cases.case_147_pilot_reflection_folded_shutters.verification.recipe import (
    RECIPE as PILOT_REFLECTION_FOLDED_SHUTTERS,
)
from spatial_benchmark.dataset.cases.case_142_stacked_archive_crossovers.verification.recipe import (
    RECIPE as STACKED_ARCHIVE_CROSSOVERS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_108_roof_canopy_rolling_ball.verification.recipe import (
    RECIPE as ROOF_CANOPY_ROLLING_BALL,
)
from spatial_benchmark.dataset.cases.archives.archived_case_109_market_planter_balance.verification.recipe import (
    RECIPE as MARKET_PLANTER_BALANCE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_110_trailhead_blade_heading.verification.recipe import (
    RECIPE as TRAILHEAD_BLADE_HEADING,
)
from spatial_benchmark.dataset.cases.archives.archived_case_111_greenhouse_basin_first_overflow.verification.recipe import (
    RECIPE as GREENHOUSE_BASIN_FIRST_OVERFLOW,
)
from spatial_benchmark.dataset.cases.archives.archived_case_112_loading_shutter_whole_trolley.verification.recipe import (
    RECIPE as LOADING_SHUTTER_WHOLE_TROLLEY,
)
from spatial_benchmark.dataset.cases.case_185_potting_cart_pitched_support.verification.recipe import (
    RECIPE as POTTING_CART_PITCHED_SUPPORT,
)
from spatial_benchmark.dataset.cases.case_186_rowing_basin_current_landing.verification.recipe import (
    RECIPE as ROWING_BASIN_CURRENT_LANDING,
)
from spatial_benchmark.dataset.cases.archives.archived_case_113_utility_tanks_equalized_level.verification.recipe import (
    RECIPE as UTILITY_TANKS_EQUALIZED_LEVEL,
)
from spatial_benchmark.dataset.cases.case_187_cafe_serving_rail_plant_clearance.verification.recipe import (
    RECIPE as CAFE_SERVING_RAIL_PLANT_CLEARANCE,
)
from spatial_benchmark.dataset.cases.case_188_museum_freight_cart_tip_along_track.verification.recipe import (
    RECIPE as MUSEUM_FREIGHT_CART_TIP_ALONG_TRACK,
)
from spatial_benchmark.dataset.cases.case_189_theater_panel_whole_sign.verification.recipe import (
    RECIPE as THEATER_PANEL_WHOLE_SIGN,
)
from spatial_benchmark.dataset.cases.case_190_parallax_stripe_badges.verification.recipe import (
    RECIPE as PARALLAX_STRIPE_BADGES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_114_halfmirror_handle.verification.recipe import (
    RECIPE as HALFMIRROR_HANDLE,
)
from spatial_benchmark.dataset.cases.case_191_dock_reflected_loop.verification.recipe import (
    RECIPE as DOCK_REFLECTED_LOOP,
)
from spatial_benchmark.dataset.cases.archives.archived_case_115_banner_lens_width.verification.recipe import (
    RECIPE as BANNER_LENS_WIDTH,
)
from spatial_benchmark.dataset.cases.archives.archived_case_116_parallel_glass_receiver.verification.recipe import (
    RECIPE as PARALLEL_GLASS_RECEIVER,
)
from spatial_benchmark.dataset.cases.case_192_thin_lens_stencil_focus.verification.recipe import (
    RECIPE as THIN_LENS_STENCIL_FOCUS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_021_stereo_ring_through_door.verification.recipe import (
    RECIPE as STEREO_RING_THROUGH_DOOR,
)
from spatial_benchmark.dataset.cases.case_194_rotating_display_width.verification.recipe import (
    RECIPE as ROTATING_DISPLAY_WIDTH,
)
from spatial_benchmark.dataset.cases.case_195_folded_wall_projector.verification.recipe import (
    RECIPE as FOLDED_WALL_PROJECTOR,
)
from spatial_benchmark.dataset.cases.case_196_pool_reflection_shadow_lintel.verification.recipe import (
    RECIPE as POOL_REFLECTION_SHADOW_LINTEL,
)
from spatial_benchmark.dataset.cases.case_197_dual_light_bands_timing.verification.recipe import (
    RECIPE as DUAL_LIGHT_BANDS_TIMING,
)
from spatial_benchmark.dataset.cases.archives.archived_case_117_studio_hatch_plumb.verification.recipe import (
    RECIPE as STUDIO_HATCH_PLUMB,
)
from spatial_benchmark.dataset.cases.archives.archived_case_118_split_rain_garden_test.verification.recipe import (
    RECIPE as SPLIT_RAIN_GARDEN_TEST,
)
from spatial_benchmark.dataset.cases.archives.archived_case_119_park_step_free_lanes.verification.recipe import (
    RECIPE as PARK_STEP_FREE_LANES,
)
from spatial_benchmark.dataset.cases.archives.archived_case_120_service_gallery_door_views.verification.recipe import (
    RECIPE as SERVICE_GALLERY_DOOR_VIEWS,
)
from spatial_benchmark.dataset.cases.archives.archived_case_121_courtyard_equalization_plinth.verification.recipe import (
    RECIPE as COURTYARD_EQUALIZATION_PLINTH,
)
from spatial_benchmark.dataset.cases.case_198_atrium_cord_stud_clearance.verification.recipe import (
    RECIPE as ATRIUM_CORD_STUD_CLEARANCE,
)
from spatial_benchmark.dataset.cases.archives.archived_case_122_river_gravel_bar_high_water.verification.recipe import (
    RECIPE as RIVER_GRAVEL_BAR_HIGH_WATER,
)
from spatial_benchmark.dataset.cases.archives.archived_case_123_constant_tide_boathouse_routes.verification.recipe import (
    RECIPE as CONSTANT_TIDE_BOATHOUSE_ROUTES,
)
from spatial_benchmark.dataset.cases.case_199_gallery_paired_sliding_screens.verification.recipe import (
    RECIPE as GALLERY_PAIRED_SLIDING_SCREENS,
)
from spatial_benchmark.dataset.cases.case_200_installation_cord_closed_rings.verification.recipe import (
    RECIPE as INSTALLATION_CORD_CLOSED_RINGS,
)

from spatial_benchmark.dataset.cases.case_079_widened_keyhole_shelf_release.verification.recipe import (
    RECIPE as WIDENED_KEYHOLE_SHELF_RELEASE,
)

from spatial_benchmark.dataset.cases.archives.archived_case_042_upright_loaded_case_openings.verification.recipe import (
    RECIPE as UPRIGHT_LOADED_CASE_OPENINGS,
)

from spatial_benchmark.dataset.cases.archives.archived_case_060_porch_canopy_locked_footprint.verification.recipe import (
    RECIPE as PORCH_CANOPY_LOCKED_FOOTPRINT,
)

from spatial_benchmark.dataset.cases.case_125_reflection_return_shield.verification.recipe import (
    RECIPE as REFLECTION_RETURN_SHIELD,
)

from spatial_benchmark.dataset.cases.case_146_reversible_slotted_screen.verification.recipe import (
    RECIPE as REVERSIBLE_SLOTTED_SCREEN,
)

from spatial_benchmark.dataset.cases.case_156_dual_phase_lockout.verification.recipe import (
    RECIPE as DUAL_PHASE_LOCKOUT,
)

from spatial_benchmark.dataset.cases.archives.archived_case_026_cafe_carrier_two_support_levels.verification.recipe import (
    RECIPE as CAFE_CARRIER_TWO_SUPPORT_LEVELS,
)

from spatial_benchmark.dataset.cases.case_193_stereo_ring_dual_pier.verification.recipe import (
    RECIPE as STEREO_RING_DUAL_PIER,
)

from spatial_benchmark.dataset.cases.case_111_keyed_kiosk_and_queue_wing.verification.recipe import (
    RECIPE as KEYED_KIOSK_AND_QUEUE_WING,
)

RECIPES = {
    "fit": Recipe(
        CLEARANCE,
        "fit",
        clearance.source,
        clearance.proofs,
        clearance.check_geometry,
        option_proofs=clearance_options.proofs,
        lean_sources=Path(fit.__file__).with_name("lean"),
    ),
    "entryway_mirror": Recipe(
        ENTRYWAY,
        "entryway",
        source.source,
        proof.proofs,
        source.check_geometry,
        source.labels,
        option_proofs=entryway_options.proofs,
        lean_sources=Path(entryway.__file__).with_name("lean"),
    ),
    "gallery_sightline": gallery_recipe(),
    "service_corridor": Recipe(
        corridor.CASE.query,
        "corridor",
        corridor_recipe.source,
        corridor_recipe.world_proofs,
        corridor_recipe.check_geometry,
        corridor_recipe.labels,
        option_proofs=corridor_recipe.option_contract,
        lean_sources=Path(corridor.__file__).with_name("lean"),
        multiple_select=True,
    ),
    "refill_cabinet": refill_recipe(),
    "greenhouse_bypass": GREENHOUSE,
    "courtyard_shadow": SHADOW,
    "hoist_transfer": HOIST,
    "canopy_ridge": CANOPY,
    "gravity_test_stand": GRAVITY,
    "scenery_rack": SCENERY,
    "counterweighted_screen": SCREEN,
    "stage_lighting": LIGHTING,
    "partition_transfer": PARTITION,
    "sign_handling_tray": SIGN_TRAY,
    "instrument_routes": INSTRUMENTS,
    "water_transfer_bench": WATER_BENCH,
    "courtyard_plinth": PLINTH,
    "park_staging_bays": PARK,
    "library_sorter": SORTER,
    "arcade_tile": ARCADE,
    "gallery_gantry": GANTRY,
    "two_mirror_inspection": MIRRORS,
    "plinth_service_rack": RACK,
    "bakery_transfer": BAKERY,
    "service_linkage": LINKAGE,
    "garden_camera_survey": GARDEN,
    "gallery_casing": CASING,
    "listening_desk": LISTENING,
    "rail_demonstrator": RAIL,
    "watering_wand_inspection": WATERING,
    "reed_patio": PATIO,
    "arts_center_terrace": ARTS_CENTER,
    "reading_room_chests": READING,
    "patio_decoration_cord": PATIO_CORD,
    "rainwater_court": RAINWATER,
    "pond_inspection_grating": POND,
    "exhibition_wing_lamp": EXHIBITION,
    "serving_board_guide": BOARD_GUIDE,
    "rain_garden_spillway": RAIN_GARDEN,
    "guest_flat_quilt": GUEST_QUILT,
    "potting_stand": POTTING_STAND,
    "print_registration_jig": PRINT_JIG,
    "wildlife_hide_sightlines": WILDLIFE_HIDE,
    "bench_sweeper": BENCH_SWEEPER,
    "planter_dip": PLANTER_DIP,
    "calibration_cassette": CALIBRATION_CASSETTE,
    "contact_die": CONTACT_DIE,
    "hoop_display": HOOP_DISPLAY,
    "resin_sections": RESIN_SECTIONS,
    "arc_layout_trolley": ARC_TROLLEY,
    "prism_cradle": PRISM_CRADLE,
    "pavilion_survey_frames": PAVILION_SURVEY,
    "tide_mark_trough": TIDE_MARK_TROUGH,
    "mooring_pull": MOORING_PULL,
    "pier_surface_tape": PIER_SURFACE_TAPE,
    "screw_lift_tabs": SCREW_LIFT_TABS,
    "mill_rail_turns": MILL_RAIL_TURNS,
    "stage_sightbank": STAGE_SIGHTBANK,
    "shrink_print": SHRINK_PRINT,
    "conservation_cradle": CONSERVATION_CRADLE,
    "pattern_stand_balance": PATTERN_STAND_BALANCE,
    "ribbon_edge": RIBBON_EDGE,
    "ravine_marker_bed": RAVINE_MARKER_BED,
    "transom_grilles": TRANSOM_GRILLES,
    "overspray_order": OVERSPRAY_ORDER,
    "headland_approach": HEADLAND_APPROACH,
    "ceramic_sign_refit": CERAMIC_SIGN_REFIT,
    "market_canopy_hubs": MARKET_CANOPY_HUBS,
    "beacon_phase_exhibit": BEACON_PHASE_EXHIBIT,
    "specimen_hood": SPECIMEN_HOOD,
    "stoneyard_stopboards": STONEYARD_STOPBOARDS,
    "tender_cords": TENDER_CORDS,
    "terrace_taper_roller": TERRACE_TAPER_ROLLER,
    "nursery_shade_fraction": NURSERY_SHADE_FRACTION,
    "laundry_door_swing": LAUNDRY_DOOR_SWING,
    "ginkgo_trellis": GINKGO_TRELLIS,
    "library_bay_lids": LIBRARY_BAY_LIDS,
    "under_sink_drip": UNDER_SINK_DRIP,
    "river_boardwalk": RIVER_BOARDWALK,
    "print_shop_cart": PRINT_SHOP_CART,
    "cabinet_chase_cord": CABINET_CHASE_CORD,
    "cafe_square_rail": CAFE_SQUARE_RAIL,
    "cafe_carrier_two_support_levels": CAFE_CARRIER_TWO_SUPPORT_LEVELS,
    "cafe_dish_stack": CAFE_DISH_STACK,
    "garden_footboard": GARDEN_FOOTBOARD,
    "bicycle_court_pennant": BICYCLE_COURT_PENNANT,
    "asymmetric_market_roof": ASYMMETRIC_MARKET_ROOF,
    "swivel_drying_rack": SWIVEL_DRYING_RACK,
    "market_contact_chain": MARKET_CONTACT_CHAIN,
    "folded_railway": FOLDED_RAILWAY,
    "coffee_riser": COFFEE_RISER,
    "yard_cradle": YARD_CRADLE,
    "potting_table_mats": POTTING_TABLE_MATS,
    "awning_shade_chains": AWNING_SHADE_CHAINS,
    "park_camera_obscura": PARK_CAMERA_OBSCURA,
    "widened_keyhole_shelf_release": WIDENED_KEYHOLE_SHELF_RELEASE,
    "keyhole_shelves": KEYHOLE_SHELVES,
    "stockroom_divider": STOCKROOM_DIVIDER,
    "arcade_fountain": ARCADE_FOUNTAIN,
    "garden_walk_ascent": GARDEN_WALK_ASCENT,
    "stencil_shadow": STENCIL_SHADOW,
    "crossing_rail": CROSSING_RAIL,
    "allotment_bisection": ALLOTMENT_BISECTION,
    "inspection_rack": INSPECTION_RACK,
    "sculpture_pointer": SCULPTURE_POINTER,
    "diagonal_panels": DIAGONAL_PANELS,
    "moving_light_survey": MOVING_LIGHT_SURVEY,
    "rotary_mirror_guards": ROTARY_MIRROR_GUARDS,
    "indexing_shuttle": INDEXING_SHUTTLE,
    "retention_walk": RETENTION_WALK,
    "gangway_spans": GANGWAY_SPANS,
    "cistern_support": CISTERN_SUPPORT,
    "indexed_sliding_shutter": INDEXED_SLIDING_SHUTTER,
    "shared_plate": SHARED_PLATE,
    "quarry_trench": QUARRY_TRENCH,
    "tile_cushions": TILE_CUSHIONS,
    "keyed_inspection_flap": KEYED_INSPECTION_FLAP,
    "strip_light_shutters": STRIP_LIGHT_SHUTTERS,
    "crescent_wand": CRESCENT_WAND,
    "inspection_guide_line": INSPECTION_GUIDE_LINE,
    "offset_guide_tray": OFFSET_GUIDE_TRAY,
    "rolling_hatch": ROLLING_HATCH,
    "ramp_grade_limits": RAMP_GRADE_LIMITS,
    "anamorphic_facade": ANAMORPHIC_FACADE,
    "walkway_terminal": WALKWAY_TERMINAL,
    "ballast_support": BALLAST_SUPPORT,
    "courtyard_echo_baffle": COURTYARD_ECHO_BAFFLE,
    "suspended_crate": SUSPENDED_CRATE,
    "compound_wedge_lift": COMPOUND_WEDGE_LIFT,
    "reset_slide_interlock": RESET_SLIDE_INTERLOCK,
    "three_plane_relay": THREE_PLANE_RELAY,
    "three_axis_insertion": THREE_AXIS_INSERTION,
    "oblique_timed_shutters": OBLIQUE_TIMED_SHUTTERS,
    "upright_loaded_case_openings": UPRIGHT_LOADED_CASE_OPENINGS,
    "elliptical_drum_frames": ELLIPTICAL_DRUM_FRAMES,
    "two_link_access_arm": TWO_LINK_ACCESS_ARM,
    "three_seat_guard": THREE_SEAT_GUARD,
    "archive_return": ARCHIVE_RETURN,
    "conservatory_screen": CONSERVATORY_SCREEN,
    "crate_corner_turn": CRATE_CORNER_TURN,
    "pendant_sashes": PENDANT_SASHES,
    "scanner_gallery": SCANNER_GALLERY,
    "costume_ribbon_mirror": COSTUME_RIBBON_MIRROR,
    "courtyard_tread_arc": COURTYARD_TREAD_ARC,
    "mezzanine_taut_cords": MEZZANINE_TAUT_CORDS,
    "gallery_glimpse_intervals": GALLERY_GLIMPSE_INTERVALS,
    "off_axis_roof_gutters": OFF_AXIS_ROOF_GUTTERS,
    "forced_frame_aperture": FORCED_FRAME_APERTURE,
    "keyed_kiosk_and_queue_wing": KEYED_KIOSK_AND_QUEUE_WING,
    "curved_kiosk_stripe": CURVED_KIOSK_STRIPE,
    "elbow_service_caps": ELBOW_SERVICE_CAPS,
    "offset_cradle_turnover": OFFSET_CRADLE_TURNOVER,
    "roller_lift_side_forks": ROLLER_LIFT_SIDE_FORKS,
    "spur_drive_mask": SPUR_DRIVE_MASK,
    "reversible_clamp_bridge": REVERSIBLE_CLAMP_BRIDGE,
    "two_baffle_settler": TWO_BAFFLE_SETTLER,
    "shelf_locking_rails": SHELF_LOCKING_RAILS,
    "retractable_shelf_cable": RETRACTABLE_SHELF_CABLE,
    "porch_canopy_locked_footprint": PORCH_CANOPY_LOCKED_FOOTPRINT,
    "folding_support_footprint": FOLDING_SUPPORT_FOOTPRINT,
    "tilted_inspection_reservoir": TILTED_INSPECTION_RESERVOIR,
    "two_hinged_covers": TWO_HINGED_COVERS,
    "reversing_seed_dispenser": REVERSING_SEED_DISPENSER,
    "complementary_face_blocks": COMPLEMENTARY_FACE_BLOCKS,
    "drawer_front_catch": DRAWER_FRONT_CATCH,
    "archive_case_turn_bays": ARCHIVE_CASE_TURN_BAYS,
    "split_level_ball_return": SPLIT_LEVEL_BALL_RETURN,
    "two_sided_loading_cut": TWO_SIDED_LOADING_CUT,
    "roof_stair_cores": ROOF_STAIR_CORES,
    "lake_shed_guide_rope": LAKE_SHED_GUIDE_ROPE,
    "three_way_rail_distributor": THREE_WAY_RAIL_DISTRIBUTOR,
    "stairwell_drop_chutes": STAIRWELL_DROP_CHUTES,
    "removable_pond_walkway": REMOVABLE_POND_WALKWAY,
    "footprints_washed_thresholds": FOOTPRINTS_WASHED_THRESHOLDS,
    "mill_guard_sweep": MILL_GUARD_SWEEP,
    "garden_reciprocal_gates": GARDEN_RECIPROCAL_GATES,
    "drafting_trammel": DRAFTING_TRAMMEL,
    "coupled_crossing_slides": COUPLED_CROSSING_SLIDES,
    "taut_cord_sweep": TAUT_CORD_SWEEP,
    "reflection_return_shield": REFLECTION_RETURN_SHIELD,
    "mirror_track_reveal": MIRROR_TRACK_REVEAL,
    "reed_swing_order": REED_SWING_ORDER,
    "keyed_lift_collars": KEYED_LIFT_COLLARS,
    "geared_pullout_trays": GEARED_PULLOUT_TRAYS,
    "sliding_inspection_slit": SLIDING_INSPECTION_SLIT,
    "rack_tilt_carriage": RACK_TILT_CARRIAGE,
    "wash_arm_hose_span": WASH_ARM_HOSE_SPAN,
    "two_lamp_yard": TWO_LAMP_YARD,
    "raised_awning_shadow": RAISED_AWNING_SHADOW,
    "two_masks_light_strip": TWO_MASKS_LIGHT_STRIP,
    "returning_mirror_beam": RETURNING_MIRROR_BEAM,
    "parallel_glass_offset": PARALLEL_GLASS_OFFSET,
    "blocked_window_banners": BLOCKED_WINDOW_BANNERS,
    "underwater_signal_window": UNDERWATER_SIGNAL_WINDOW,
    "opposed_shutter_timing": OPPOSED_SHUTTER_TIMING,
    "apparent_edge_slope": APPARENT_EDGE_SLOPE,
    "clipped_mirror_bar_width": CLIPPED_MIRROR_BAR_WIDTH,
    "dual_sight_mirror_gallery": DUAL_SIGHT_MIRROR_GALLERY,
    "mirror_two_legs_sleeve": MIRROR_TWO_LEGS_SLEEVE,
    "mirror_window_handoff": MIRROR_WINDOW_HANDOFF,
    "sloped_window_majority": SLOPED_WINDOW_MAJORITY,
    "projected_bands_overlap": PROJECTED_BANDS_OVERLAP,
    "reflected_label_depth_rack": REFLECTED_LABEL_DEPTH_RACK,
    "opposed_shutter_double_glimpse": OPPOSED_SHUTTER_DOUBLE_GLIMPSE,
    "perspective_order_excursion": PERSPECTIVE_ORDER_EXCURSION,
    "finite_corner_mirror_relay": FINITE_CORNER_MIRROR_RELAY,
    "opposed_refraction_grates": OPPOSED_REFRACTION_GRATES,
    "double_release_cam_windows": DOUBLE_RELEASE_CAM_WINDOWS,
    "oblique_scope_panel_aspect": OBLIQUE_SCOPE_PANEL_ASPECT,
    "capped_spur_garden_circuits": CAPPED_SPUR_GARDEN_CIRCUITS,
    "lost_motion_flag_order": LOST_MOTION_FLAG_ORDER,
    "reversible_duct_cassettes": REVERSIBLE_DUCT_CASSETTES,
    "perspective_display_strips": PERSPECTIVE_DISPLAY_STRIPS,
    "turning_cover_apertures": TURNING_COVER_APERTURES,
    "first_blue_single_red_strike": FIRST_BLUE_SINGLE_RED_STRIKE,
    "staged_spillway_basin_graph": STAGED_SPILLWAY_BASIN_GRAPH,
    "pinhole_receiver_inversion": PINHOLE_RECEIVER_INVERSION,
    "full_portrait_finite_reflection": FULL_PORTRAIT_FINITE_REFLECTION,
    "two_guide_triangulation_portal": TWO_GUIDE_TRIANGULATION_PORTAL,
    "either_order_finite_reflection": EITHER_ORDER_FINITE_REFLECTION,
    "reversible_slotted_screen": REVERSIBLE_SLOTTED_SCREEN,
    "joined_occlusion_projection": JOINED_OCCLUSION_PROJECTION,
    "two_shadow_tips_hidden_post": TWO_SHADOW_TIPS_HIDDEN_POST,
    "two_ambiguous_channels_and_hood": TWO_AMBIGUOUS_CHANNELS_AND_HOOD,
    "registered_parallax_order_reversal": REGISTERED_PARALLAX_ORDER_REVERSAL,
    "oppositely_clipped_mask_shadows": OPPOSITELY_CLIPPED_MASK_SHADOWS,
    "belt_probe_registration": BELT_PROBE_REGISTRATION,
    "opposed_tray_release": OPPOSED_TRAY_RELEASE,
    "roof_over_track_crest": ROOF_OVER_TRACK_CREST,
    "return_scan_double_exposure": RETURN_SCAN_DOUBLE_EXPOSURE,
    "dual_cam_exposure_dwell": DUAL_CAM_EXPOSURE_DWELL,
    "ratchet_slack_second_reach": RATCHET_SLACK_SECOND_REACH,
    "orthogonal_sled_crossing": ORTHOGONAL_SLED_CROSSING,
    "reversible_hot_zone_dwell": REVERSIBLE_HOT_ZONE_DWELL,
    "dual_phase_lockout": DUAL_PHASE_LOCKOUT,
    "drive_slot_count_with_lockout": DRIVE_SLOT_COUNT_WITH_LOCKOUT,
    "crossing_gantry_peak_hazard": CROSSING_GANTRY_PEAK_HAZARD,
    "tripod_feet_rotated_shelf": TRIPOD_FEET_ROTATED_SHELF,
    "turned_crate_stepped_doors": TURNED_CRATE_STEPPED_DOORS,
    "raised_pans_split_spout": RAISED_PANS_SPLIT_SPOUT,
    "two_level_disjoint_trolley_routes": TWO_LEVEL_DISJOINT_TROLLEY_ROUTES,
    "ballast_tray_support_and_torque": BALLAST_TRAY_SUPPORT_AND_TORQUE,
    "keyed_reflected_tower_bearings": KEYED_REFLECTED_TOWER_BEARINGS,
    "paired_trays_overflow_volume": PAIRED_TRAYS_OVERFLOW_VOLUME,
    "opposed_headed_transfer_release": OPPOSED_HEADED_TRANSFER_RELEASE,
    "separated_braces_loading_anchors": SEPARATED_BRACES_LOADING_ANCHORS,
    "six_slot_transfer_lock_and_lintel": SIX_SLOT_TRANSFER_LOCK_AND_LINTEL,
    "roof_canopy_rolling_ball": ROOF_CANOPY_ROLLING_BALL,
    "market_planter_balance": MARKET_PLANTER_BALANCE,
    "trailhead_blade_heading": TRAILHEAD_BLADE_HEADING,
    "greenhouse_basin_first_overflow": GREENHOUSE_BASIN_FIRST_OVERFLOW,
    "loading_shutter_whole_trolley": LOADING_SHUTTER_WHOLE_TROLLEY,
    "potting_cart_pitched_support": POTTING_CART_PITCHED_SUPPORT,
    "rowing_basin_current_landing": ROWING_BASIN_CURRENT_LANDING,
    "utility_tanks_equalized_level": UTILITY_TANKS_EQUALIZED_LEVEL,
    "cafe_serving_rail_plant_clearance": CAFE_SERVING_RAIL_PLANT_CLEARANCE,
    "museum_freight_cart_tip_along_track": MUSEUM_FREIGHT_CART_TIP_ALONG_TRACK,
    "theater_panel_whole_sign": THEATER_PANEL_WHOLE_SIGN,
    "parallax_stripe_badges": PARALLAX_STRIPE_BADGES,
    "halfmirror_handle": HALFMIRROR_HANDLE,
    "dock_reflected_loop": DOCK_REFLECTED_LOOP,
    "banner_lens_width": BANNER_LENS_WIDTH,
    "parallel_glass_receiver": PARALLEL_GLASS_RECEIVER,
    "thin_lens_stencil_focus": THIN_LENS_STENCIL_FOCUS,
    "stereo_ring_dual_pier": STEREO_RING_DUAL_PIER,
    "stereo_ring_through_door": STEREO_RING_THROUGH_DOOR,
    "rotating_display_width": ROTATING_DISPLAY_WIDTH,
    "folded_wall_projector": FOLDED_WALL_PROJECTOR,
    "pool_reflection_shadow_lintel": POOL_REFLECTION_SHADOW_LINTEL,
    "dual_light_bands_timing": DUAL_LIGHT_BANDS_TIMING,
    "studio_hatch_plumb": STUDIO_HATCH_PLUMB,
    "split_rain_garden_test": SPLIT_RAIN_GARDEN_TEST,
    "park_step_free_lanes": PARK_STEP_FREE_LANES,
    "service_gallery_door_views": SERVICE_GALLERY_DOOR_VIEWS,
    "courtyard_equalization_plinth": COURTYARD_EQUALIZATION_PLINTH,
    "atrium_cord_stud_clearance": ATRIUM_CORD_STUD_CLEARANCE,
    "river_gravel_bar_high_water": RIVER_GRAVEL_BAR_HIGH_WATER,
    "constant_tide_boathouse_routes": CONSTANT_TIDE_BOATHOUSE_ROUTES,
    "gallery_paired_sliding_screens": GALLERY_PAIRED_SLIDING_SCREENS,
    "installation_cord_closed_rings": INSTALLATION_CORD_CLOSED_RINGS,
    "seated_cassette_tab_slit": SEATED_CASSETTE_TAB_SLIT,
    "green_stair_rear_exit": GREEN_STAIR_REAR_EXIT,
    "drawer_stop_shoulder": DRAWER_STOP_SHOULDER,
    "two_detented_sight_panels": TWO_DETENTED_SIGHT_PANELS,
    "empty_track_pickup": EMPTY_TRACK_PICKUP,
    "height_limited_tag_sightings": HEIGHT_LIMITED_TAG_SIGHTINGS,
    "lamp_pin_calibration_shade": LAMP_PIN_CALIBRATION_SHADE,
    "blind_cassette_radiographs": BLIND_CASSETTE_RADIOGRAPHS,
    "hanging_sign_pad_triangles": HANGING_SIGN_PAD_TRIANGLES,
    "bounded_quarry_layer": BOUNDED_QUARRY_LAYER,
    "yard_inspection_ports": YARD_INSPECTION_PORTS,
    "high_shelf_parallax": HIGH_SHELF_PARALLAX,
    "tangent_floor_rail": TANGENT_FLOOR_RAIL,
    "stage_reticle_visible_width": STAGE_RETICLE_VISIBLE_WIDTH,
    "loading_cage_cable_limits": LOADING_CAGE_CABLE_LIMITS,
    "film_gate_episodes": FILM_GATE_EPISODES,
    "striker_vane_first_hit": STRIKER_VANE_FIRST_HIT,
    "fork_latch_intersection": FORK_LATCH_INTERSECTION,
    "double_canopy_gap": DOUBLE_CANOPY_GAP,
    "counter_gear_first_white": COUNTER_GEAR_FIRST_WHITE,
    "service_wing_gate_cut": SERVICE_WING_GATE_CUT,
    "spillboard_return_overpass": SPILLBOARD_RETURN_OVERPASS,
    "crossed_runner_floor_contacts": CROSSED_RUNNER_FLOOR_CONTACTS,
    "closed_lift_frame_linkage": CLOSED_LIFT_FRAME_LINKAGE,
    "roof_stair_closed_trips": ROOF_STAIR_CLOSED_TRIPS,
    "dock_receiver_shaded_strip": DOCK_RECEIVER_SHADED_STRIP,
    "nursery_operating_spray_footprint": NURSERY_OPERATING_SPRAY_FOOTPRINT,
    "immersed_slot_ray_split": IMMERSED_SLOT_RAY_SPLIT,
    "two_screen_whole_strip_light": TWO_SCREEN_WHOLE_STRIP_LIGHT,
    "cabinet_brace_quarter_turn": CABINET_BRACE_QUARTER_TURN,
    "keyed_rotary_carrier": KEYED_ROTARY_CARRIER,
    "opposed_sleeve_trial_rods": OPPOSED_SLEEVE_TRIAL_RODS,
    "swept_camera_sign_visibility": SWEPT_CAMERA_SIGN_VISIBILITY,
    "folded_tank_connected_mats": FOLDED_TANK_CONNECTED_MATS,
    "pilot_reflection_folded_shutters": PILOT_REFLECTION_FOLDED_SHUTTERS,
    "stacked_archive_crossovers": STACKED_ARCHIVE_CROSSOVERS,
}


def recipe(case_id: str) -> Recipe:
    if case_id not in RECIPES:
        raise ValueError(f"No supported verification for {case_id}.")
    return RECIPES[case_id]
