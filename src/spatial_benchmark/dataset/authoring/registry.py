"""Authored case definitions keyed by their stable CLI IDs."""

from spatial_benchmark.dataset.authoring.pipeline import snapshot_config
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import INDOOR_PRESETS
from spatial_benchmark.dataset.cases.case_001_gallery_sightline.case import (
    CASE as GALLERY,
)
from spatial_benchmark.dataset.cases.case_002_service_linkage.case import (
    CASE as LINKAGE,
)
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.case import (
    CASE as MIRRORS,
)
from spatial_benchmark.dataset.cases.case_004_exhibition_wing.case import (
    CASE as EXHIBITION,
)
from spatial_benchmark.dataset.cases.case_005_service_corridor.case import (
    CASE as CORRIDOR,
)
from spatial_benchmark.dataset.cases.case_006_sign_handling_tray.case import (
    CASE as SIGN_TRAY,
)
from spatial_benchmark.dataset.cases.case_007_watering_wand.case import (
    CASE as WATERING,
)
from spatial_benchmark.dataset.cases.case_008_arts_center.case import (
    CASE as ARTS_CENTER,
)
from spatial_benchmark.dataset.cases.case_009_hoist_transfer.case import CASE as HOIST
from spatial_benchmark.dataset.cases.case_010_rail_demonstrator.case import (
    CASE as RAIL,
)
from spatial_benchmark.dataset.cases.case_011_instrument_routes.case import (
    CASE as INSTRUMENTS,
)
from spatial_benchmark.dataset.cases.case_012_stage_lighting.case import (
    CASE as LIGHTING,
)
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.case import (
    CASE as GUEST_QUILT,
)
from spatial_benchmark.dataset.cases.case_014_park_staging_bays.case import (
    CASE as PARK,
)
from spatial_benchmark.dataset.cases.case_015_scenery_rack.case import CASE as SCENERY
from spatial_benchmark.dataset.cases.case_016_arcade_tile.case import (
    CASE as ARCADE,
)
from spatial_benchmark.dataset.cases.case_017_reading_room.case import (
    CASE as READING,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.case import (
    CASE as ENTRYWAY,
)
from spatial_benchmark.dataset.cases.case_019_courtyard_shadow.case import (
    CASE as SHADOW,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.case import (
    CASE as RACK,
)
from spatial_benchmark.dataset.cases.case_021_library_sorter.case import (
    CASE as SORTER,
)
from spatial_benchmark.dataset.cases.case_022_rainwater_court.case import (
    CASE as RAINWATER,
)
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.case import (
    CASE as GANTRY,
)
from spatial_benchmark.dataset.cases.case_024_print_jig.case import (
    CASE as PRINT_JIG,
)
from spatial_benchmark.dataset.cases.case_025_counterweighted_screen.case import (
    CASE as SCREEN,
)
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.case import (
    CASE as RAIN_GARDEN,
)
from spatial_benchmark.dataset.cases.case_027_garden_camera_survey.case import (
    CASE as GARDEN,
)
from spatial_benchmark.dataset.cases.case_028_reed_patio.case import (
    CASE as PATIO,
)
from spatial_benchmark.dataset.cases.case_029_partition_transfer.case import (
    CASE as PARTITION,
)
from spatial_benchmark.dataset.cases.case_030_courtyard_plinth.case import (
    CASE as PLINTH,
)
from spatial_benchmark.dataset.cases.case_031_gallery_casing.case import (
    CASE as CASING,
)
from spatial_benchmark.dataset.cases.case_032_planter_dip.case import (
    CASE as PLANTER_DIP,
)
from spatial_benchmark.dataset.cases.case_033_potting_stand.case import (
    CASE as POTTING_STAND,
)
from spatial_benchmark.dataset.cases.case_034_gravity_test_stand.case import (
    CASE as GRAVITY,
)
from spatial_benchmark.dataset.cases.case_035_bakery_transfer.case import (
    CASE as BAKERY,
)
from spatial_benchmark.dataset.cases.case_036_pond_grating.case import (
    CASE as POND,
)
from spatial_benchmark.dataset.cases.case_037_greenhouse_bypass.case import (
    CASE as GREENHOUSE,
)
from spatial_benchmark.dataset.cases.case_038_patio_cord.case import (
    CASE as PATIO_CORD,
)
from spatial_benchmark.dataset.cases.case_039_workbench_fit.case import CASE as FIT
from spatial_benchmark.dataset.cases.case_040_calibration_cassette.case import (
    CASE as CALIBRATION_CASSETTE,
)
from spatial_benchmark.dataset.cases.case_041_contact_die.case import (
    CASE as CONTACT_DIE,
)
from spatial_benchmark.dataset.cases.case_042_hoop_display.case import (
    CASE as HOOP_DISPLAY,
)
from spatial_benchmark.dataset.cases.case_043_resin_sections.case import (
    CASE as RESIN_SECTIONS,
)
from spatial_benchmark.dataset.cases.case_044_arc_layout_trolley.case import (
    CASE as ARC_TROLLEY,
)
from spatial_benchmark.dataset.cases.case_045_prism_cradle.case import (
    CASE as PRISM_CRADLE,
)
from spatial_benchmark.dataset.cases.case_046_pavilion_survey_frames.case import (
    CASE as PAVILION_SURVEY,
)
from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.case import (
    CASE as TIDE_MARK_TROUGH,
)
from spatial_benchmark.dataset.cases.case_048_mooring_pull.case import (
    CASE as MOORING_PULL,
)
from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.case import (
    CASE as PIER_SURFACE_TAPE,
)
from spatial_benchmark.dataset.cases.case_050_screw_lift_tabs.case import (
    CASE as SCREW_LIFT_TABS,
)
from spatial_benchmark.dataset.cases.case_051_mill_rail_turns.case import (
    CASE as MILL_RAIL_TURNS,
)
from spatial_benchmark.dataset.cases.case_052_stage_sightbank.case import (
    CASE as STAGE_SIGHTBANK,
)
from spatial_benchmark.dataset.cases.case_053_shrink_print.case import (
    CASE as SHRINK_PRINT,
)
from spatial_benchmark.dataset.cases.case_054_conservation_cradle.case import (
    CASE as CONSERVATION_CRADLE,
)
from spatial_benchmark.dataset.cases.case_055_pattern_stand_balance.case import (
    CASE as PATTERN_STAND_BALANCE,
)
from spatial_benchmark.dataset.cases.case_056_ribbon_edge.case import (
    CASE as RIBBON_EDGE,
)
from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.case import (
    CASE as RAVINE_MARKER_BED,
)
from spatial_benchmark.dataset.cases.case_058_transom_grilles.case import (
    CASE as TRANSOM_GRILLES,
)
from spatial_benchmark.dataset.cases.case_059_overspray_order.case import (
    CASE as OVERSPRAY_ORDER,
)
from spatial_benchmark.dataset.cases.case_060_headland_approach.case import (
    CASE as HEADLAND_APPROACH,
)
from spatial_benchmark.dataset.cases.case_061_ceramic_sign_refit.case import (
    CASE as CERAMIC_SIGN_REFIT,
)
from spatial_benchmark.dataset.cases.case_062_market_canopy_hubs.case import (
    CASE as MARKET_CANOPY_HUBS,
)
from spatial_benchmark.dataset.cases.case_063_beacon_phase_exhibit.case import (
    CASE as BEACON_PHASE_EXHIBIT,
)
from spatial_benchmark.dataset.cases.case_064_specimen_hood.case import (
    CASE as SPECIMEN_HOOD,
)
from spatial_benchmark.dataset.cases.case_065_stoneyard_stopboards.case import (
    CASE as STONEYARD_STOPBOARDS,
)
from spatial_benchmark.dataset.cases.case_066_opposed_sleeve_trial_rods.case import (
    CASE as OPPOSED_SLEEVE_TRIAL_RODS,
)
from spatial_benchmark.dataset.cases.case_067_tender_cord_routes.case import (
    CASE as TENDER_CORDS,
)
from spatial_benchmark.dataset.cases.case_068_terrace_taper_roller.case import (
    CASE as TERRACE_TAPER_ROLLER,
)
from spatial_benchmark.dataset.cases.case_069_nursery_shade_fraction.case import (
    CASE as NURSERY_SHADE_FRACTION,
)
from spatial_benchmark.dataset.cases.case_070_laundry_door_swing.case import (
    CASE as LAUNDRY_DOOR_SWING,
)
from spatial_benchmark.dataset.cases.case_071_ginkgo_trellis.case import (
    CASE as GINKGO_TRELLIS,
)
from spatial_benchmark.dataset.cases.case_072_library_bay_lids.case import (
    CASE as LIBRARY_BAY_LIDS,
)
from spatial_benchmark.dataset.cases.case_073_river_boardwalk.case import (
    CASE as RIVER_BOARDWALK,
)
from spatial_benchmark.dataset.cases.case_074_print_shop_cart.case import (
    CASE as PRINT_SHOP_CART,
)
from spatial_benchmark.dataset.cases.case_075_cafe_square_rail.case import (
    CASE as CAFE_SQUARE_RAIL,
)
from spatial_benchmark.dataset.cases.case_076_bicycle_court_pennant.case import (
    CASE as BICYCLE_COURT_PENNANT,
)
from spatial_benchmark.dataset.cases.case_077_market_contact_chain.case import (
    CASE as MARKET_CONTACT_CHAIN,
)
from spatial_benchmark.dataset.cases.case_078_park_camera_obscura.case import (
    CASE as PARK_CAMERA_OBSCURA,
)
from spatial_benchmark.dataset.cases.case_079_widened_keyhole_shelf_release.case import (
    CASE as WIDENED_KEYHOLE_SHELF_RELEASE,
)
from spatial_benchmark.dataset.cases.case_080_stencil_shadow.case import (
    CASE as STENCIL_SHADOW,
)
from spatial_benchmark.dataset.cases.case_081_crossing_rail.case import (
    CASE as CROSSING_RAIL,
)
from spatial_benchmark.dataset.cases.case_082_inspection_rack.case import (
    CASE as INSPECTION_RACK,
)
from spatial_benchmark.dataset.cases.case_083_moving_light_survey.case import (
    CASE as MOVING_LIGHT_SURVEY,
)
from spatial_benchmark.dataset.cases.case_084_rotary_mirror_guards.case import (
    CASE as ROTARY_MIRROR_GUARDS,
)
from spatial_benchmark.dataset.cases.case_085_strip_light_shutters.case import (
    CASE as STRIP_LIGHT_SHUTTERS,
)
from spatial_benchmark.dataset.cases.case_086_indexed_sliding_shutter.case import (
    CASE as INDEXED_SLIDING_SHUTTER,
)
from spatial_benchmark.dataset.cases.case_087_anamorphic_facade.case import (
    CASE as ANAMORPHIC_FACADE,
)
from spatial_benchmark.dataset.cases.case_088_three_plane_relay.case import (
    CASE as THREE_PLANE_RELAY,
)
from spatial_benchmark.dataset.cases.case_089_oblique_timed_shutters.case import (
    CASE as OBLIQUE_TIMED_SHUTTERS,
)
from spatial_benchmark.dataset.cases.case_090_indexing_shuttle.case import (
    CASE as INDEXING_SHUTTLE,
)
from spatial_benchmark.dataset.cases.case_091_crescent_wand.case import (
    CASE as CRESCENT_WAND,
)
from spatial_benchmark.dataset.cases.case_092_suspended_crate.case import (
    CASE as SUSPENDED_CRATE,
)
from spatial_benchmark.dataset.cases.case_093_compound_wedge_lift.case import (
    CASE as COMPOUND_WEDGE_LIFT,
)
from spatial_benchmark.dataset.cases.case_094_three_axis_insertion.case import (
    CASE as THREE_AXIS_INSERTION,
)
from spatial_benchmark.dataset.cases.case_095_two_link_access_arm.case import (
    CASE as TWO_LINK_ACCESS_ARM,
)
from spatial_benchmark.dataset.cases.case_096_three_seat_guard.case import (
    CASE as THREE_SEAT_GUARD,
)
from spatial_benchmark.dataset.cases.case_097_retention_walk.case import (
    CASE as RETENTION_WALK,
)
from spatial_benchmark.dataset.cases.case_098_cistern_support.case import (
    CASE as CISTERN_SUPPORT,
)
from spatial_benchmark.dataset.cases.case_099_shared_plate.case import (
    CASE as SHARED_PLATE,
)
from spatial_benchmark.dataset.cases.case_100_quarry_trench.case import (
    CASE as QUARRY_TRENCH,
)
from spatial_benchmark.dataset.cases.case_101_tile_cushions.case import (
    CASE as TILE_CUSHIONS,
)
from spatial_benchmark.dataset.cases.case_102_ballast_support.case import (
    CASE as BALLAST_SUPPORT,
)
from spatial_benchmark.dataset.cases.case_103_archive_return.case import (
    CASE as ARCHIVE_RETURN,
)
from spatial_benchmark.dataset.cases.case_104_crate_corner_turn.case import (
    CASE as CRATE_CORNER_TURN,
)
from spatial_benchmark.dataset.cases.case_105_scanner_gallery.case import (
    CASE as SCANNER_GALLERY,
)
from spatial_benchmark.dataset.cases.case_106_costume_ribbon_mirror.case import (
    CASE as COSTUME_RIBBON_MIRROR,
)
from spatial_benchmark.dataset.cases.case_107_courtyard_tread_arc.case import (
    CASE as COURTYARD_TREAD_ARC,
)
from spatial_benchmark.dataset.cases.case_108_folded_tank_connected_mats.case import (
    CASE as FOLDED_TANK_CONNECTED_MATS,
)
from spatial_benchmark.dataset.cases.case_109_gallery_glimpse_intervals.case import (
    CASE as GALLERY_GLIMPSE_INTERVALS,
)
from spatial_benchmark.dataset.cases.case_110_off_axis_roof_gutters.case import (
    CASE as OFF_AXIS_ROOF_GUTTERS,
)
from spatial_benchmark.dataset.cases.case_111_keyed_kiosk_and_queue_wing.case import (
    CASE as KEYED_KIOSK_AND_QUEUE_WING,
)
from spatial_benchmark.dataset.cases.case_112_elbow_service_caps.case import (
    CASE as ELBOW_SERVICE_CAPS,
)
from spatial_benchmark.dataset.cases.case_113_offset_cradle_turnover.case import (
    CASE as OFFSET_CRADLE_TURNOVER,
)
from spatial_benchmark.dataset.cases.case_114_retractable_shelf_cable.case import (
    CASE as RETRACTABLE_SHELF_CABLE,
)
from spatial_benchmark.dataset.cases.case_115_drawer_front_catch.case import (
    CASE as DRAWER_FRONT_CATCH,
)
from spatial_benchmark.dataset.cases.case_116_archive_case_turn_bays.case import (
    CASE as ARCHIVE_CASE_TURN_BAYS,
)
from spatial_benchmark.dataset.cases.case_117_two_sided_loading_cut.case import (
    CASE as TWO_SIDED_LOADING_CUT,
)
from spatial_benchmark.dataset.cases.case_118_swept_camera_sign_visibility.case import (
    CASE as SWEPT_CAMERA_SIGN_VISIBILITY,
)
from spatial_benchmark.dataset.cases.case_119_three_way_rail_distributor.case import (
    CASE as THREE_WAY_RAIL_DISTRIBUTOR,
)
from spatial_benchmark.dataset.cases.case_120_stairwell_drop_chutes.case import (
    CASE as STAIRWELL_DROP_CHUTES,
)
from spatial_benchmark.dataset.cases.case_121_removable_pond_walkway.case import (
    CASE as REMOVABLE_POND_WALKWAY,
)
from spatial_benchmark.dataset.cases.case_122_footprints_washed_thresholds.case import (
    CASE as FOOTPRINTS_WASHED_THRESHOLDS,
)
from spatial_benchmark.dataset.cases.case_123_keyed_rotary_carrier.case import (
    CASE as KEYED_ROTARY_CARRIER,
)
from spatial_benchmark.dataset.cases.case_124_drafting_trammel.case import (
    CASE as DRAFTING_TRAMMEL,
)
from spatial_benchmark.dataset.cases.case_125_reflection_return_shield.case import (
    CASE as REFLECTION_RETURN_SHIELD,
)
from spatial_benchmark.dataset.cases.case_126_reed_swing_order.case import (
    CASE as REED_SWING_ORDER,
)
from spatial_benchmark.dataset.cases.case_127_keyed_lift_collars.case import (
    CASE as KEYED_LIFT_COLLARS,
)
from spatial_benchmark.dataset.cases.case_128_geared_pullout_trays.case import (
    CASE as GEARED_PULLOUT_TRAYS,
)
from spatial_benchmark.dataset.cases.case_129_rack_tilt_carriage.case import (
    CASE as RACK_TILT_CARRIAGE,
)
from spatial_benchmark.dataset.cases.case_130_wash_arm_hose_span.case import (
    CASE as WASH_ARM_HOSE_SPAN,
)
from spatial_benchmark.dataset.cases.case_131_two_lamp_yard.case import (
    CASE as TWO_LAMP_YARD,
)
from spatial_benchmark.dataset.cases.case_132_two_masks_light_strip.case import (
    CASE as TWO_MASKS_LIGHT_STRIP,
)
from spatial_benchmark.dataset.cases.case_133_returning_mirror_beam.case import (
    CASE as RETURNING_MIRROR_BEAM,
)
from spatial_benchmark.dataset.cases.case_134_blocked_window_banners.case import (
    CASE as BLOCKED_WINDOW_BANNERS,
)
from spatial_benchmark.dataset.cases.case_135_mirror_two_legs_sleeve.case import (
    CASE as MIRROR_TWO_LEGS_SLEEVE,
)
from spatial_benchmark.dataset.cases.case_136_mirror_window_handoff.case import (
    CASE as MIRROR_WINDOW_HANDOFF,
)
from spatial_benchmark.dataset.cases.case_137_sloped_window_majority.case import (
    CASE as SLOPED_WINDOW_MAJORITY,
)
from spatial_benchmark.dataset.cases.case_138_reflected_label_depth_rack.case import (
    CASE as REFLECTED_LABEL_DEPTH_RACK,
)
from spatial_benchmark.dataset.cases.case_139_opposed_shutter_double_glimpse.case import (
    CASE as OPPOSED_SHUTTER_DOUBLE_GLIMPSE,
)
from spatial_benchmark.dataset.cases.case_140_perspective_order_excursion.case import (
    CASE as PERSPECTIVE_ORDER_EXCURSION,
)
from spatial_benchmark.dataset.cases.case_141_opposed_refraction_grates.case import (
    CASE as OPPOSED_REFRACTION_GRATES,
)
from spatial_benchmark.dataset.cases.case_142_stacked_archive_crossovers.case import (
    CASE as STACKED_ARCHIVE_CROSSOVERS,
)
from spatial_benchmark.dataset.cases.case_143_double_release_cam_windows.case import (
    CASE as DOUBLE_RELEASE_CAM_WINDOWS,
)
from spatial_benchmark.dataset.cases.case_144_reversible_duct_cassettes.case import (
    CASE as REVERSIBLE_DUCT_CASSETTES,
)
from spatial_benchmark.dataset.cases.case_145_either_order_finite_reflection.case import (
    CASE as EITHER_ORDER_FINITE_REFLECTION,
)
from spatial_benchmark.dataset.cases.case_146_reversible_slotted_screen.case import (
    CASE as REVERSIBLE_SLOTTED_SCREEN,
)
from spatial_benchmark.dataset.cases.case_147_pilot_reflection_folded_shutters.case import (
    CASE as PILOT_REFLECTION_FOLDED_SHUTTERS,
)
from spatial_benchmark.dataset.cases.case_148_two_shadow_tips_hidden_post.case import (
    CASE as TWO_SHADOW_TIPS_HIDDEN_POST,
)
from spatial_benchmark.dataset.cases.case_149_two_ambiguous_channels_and_hood.case import (
    CASE as TWO_AMBIGUOUS_CHANNELS_AND_HOOD,
)
from spatial_benchmark.dataset.cases.case_150_registered_parallax_order_reversal.case import (
    CASE as REGISTERED_PARALLAX_ORDER_REVERSAL,
)
from spatial_benchmark.dataset.cases.case_151_oppositely_clipped_mask_shadows.case import (
    CASE as OPPOSITELY_CLIPPED_MASK_SHADOWS,
)
from spatial_benchmark.dataset.cases.case_152_return_scan_double_exposure.case import (
    CASE as RETURN_SCAN_DOUBLE_EXPOSURE,
)
from spatial_benchmark.dataset.cases.case_153_ratchet_slack_second_reach.case import (
    CASE as RATCHET_SLACK_SECOND_REACH,
)
from spatial_benchmark.dataset.cases.case_154_orthogonal_sled_crossing.case import (
    CASE as ORTHOGONAL_SLED_CROSSING,
)
from spatial_benchmark.dataset.cases.case_155_reversible_hot_zone_dwell.case import (
    CASE as REVERSIBLE_HOT_ZONE_DWELL,
)
from spatial_benchmark.dataset.cases.case_156_dual_phase_lockout.case import (
    CASE as DUAL_PHASE_LOCKOUT,
)
from spatial_benchmark.dataset.cases.case_157_crossing_gantry_peak_hazard.case import (
    CASE as CROSSING_GANTRY_PEAK_HAZARD,
)
from spatial_benchmark.dataset.cases.case_158_raised_pans_split_spout.case import (
    CASE as RAISED_PANS_SPLIT_SPOUT,
)
from spatial_benchmark.dataset.cases.case_159_two_level_disjoint_trolley_routes.case import (
    CASE as TWO_LEVEL_DISJOINT_TROLLEY_ROUTES,
)
from spatial_benchmark.dataset.cases.case_160_ballast_tray_support_and_torque.case import (
    CASE as BALLAST_TRAY_SUPPORT_AND_TORQUE,
)
from spatial_benchmark.dataset.cases.case_161_paired_trays_overflow_volume.case import (
    CASE as PAIRED_TRAYS_OVERFLOW_VOLUME,
)
from spatial_benchmark.dataset.cases.case_162_opposed_headed_transfer_release.case import (
    CASE as OPPOSED_HEADED_TRANSFER_RELEASE,
)
from spatial_benchmark.dataset.cases.case_163_separated_braces_loading_anchors.case import (
    CASE as SEPARATED_BRACES_LOADING_ANCHORS,
)
from spatial_benchmark.dataset.cases.case_164_six_slot_transfer_lock_and_lintel.case import (
    CASE as SIX_SLOT_TRANSFER_LOCK_AND_LINTEL,
)
from spatial_benchmark.dataset.cases.case_165_green_stair_rear_exit.case import (
    CASE as GREEN_STAIR_REAR_EXIT,
)
from spatial_benchmark.dataset.cases.case_166_empty_track_pickup.case import (
    CASE as EMPTY_TRACK_PICKUP,
)
from spatial_benchmark.dataset.cases.case_167_height_limited_tag_sightings.case import (
    CASE as HEIGHT_LIMITED_TAG_SIGHTINGS,
)
from spatial_benchmark.dataset.cases.case_168_lamp_pin_calibration_shade.case import (
    CASE as LAMP_PIN_CALIBRATION_SHADE,
)
from spatial_benchmark.dataset.cases.case_169_blind_cassette_radiographs.case import (
    CASE as BLIND_CASSETTE_RADIOGRAPHS,
)
from spatial_benchmark.dataset.cases.case_170_hanging_sign_pad_triangles.case import (
    CASE as HANGING_SIGN_PAD_TRIANGLES,
)
from spatial_benchmark.dataset.cases.case_171_bounded_quarry_layer.case import (
    CASE as BOUNDED_QUARRY_LAYER,
)
from spatial_benchmark.dataset.cases.case_172_tangent_floor_rail.case import (
    CASE as TANGENT_FLOOR_RAIL,
)
from spatial_benchmark.dataset.cases.case_173_stage_reticle_visible_width.case import (
    CASE as STAGE_RETICLE_VISIBLE_WIDTH,
)
from spatial_benchmark.dataset.cases.case_174_loading_cage_cable_limits.case import (
    CASE as LOADING_CAGE_CABLE_LIMITS,
)
from spatial_benchmark.dataset.cases.case_175_film_gate_episodes.case import (
    CASE as FILM_GATE_EPISODES,
)
from spatial_benchmark.dataset.cases.case_176_striker_vane_first_hit.case import (
    CASE as STRIKER_VANE_FIRST_HIT,
)
from spatial_benchmark.dataset.cases.case_177_fork_latch_intersection.case import (
    CASE as FORK_LATCH_INTERSECTION,
)
from spatial_benchmark.dataset.cases.case_178_double_canopy_gap.case import (
    CASE as DOUBLE_CANOPY_GAP,
)
from spatial_benchmark.dataset.cases.case_179_counter_gear_first_white.case import (
    CASE as COUNTER_GEAR_FIRST_WHITE,
)
from spatial_benchmark.dataset.cases.case_180_spillboard_return_overpass.case import (
    CASE as SPILLBOARD_RETURN_OVERPASS,
)
from spatial_benchmark.dataset.cases.case_181_crossed_runner_floor_contacts.case import (
    CASE as CROSSED_RUNNER_FLOOR_CONTACTS,
)
from spatial_benchmark.dataset.cases.case_182_nursery_operating_spray_footprint.case import (
    CASE as NURSERY_OPERATING_SPRAY_FOOTPRINT,
)
from spatial_benchmark.dataset.cases.case_183_immersed_slot_ray_split.case import (
    CASE as IMMERSED_SLOT_RAY_SPLIT,
)
from spatial_benchmark.dataset.cases.case_184_two_screen_whole_strip_light.case import (
    CASE as TWO_SCREEN_WHOLE_STRIP_LIGHT,
)
from spatial_benchmark.dataset.cases.case_185_potting_cart_pitched_support.case import (
    CASE as POTTING_CART_PITCHED_SUPPORT,
)
from spatial_benchmark.dataset.cases.case_186_rowing_basin_current_landing.case import (
    CASE as ROWING_BASIN_CURRENT_LANDING,
)
from spatial_benchmark.dataset.cases.case_187_cafe_serving_rail_plant_clearance.case import (
    CASE as CAFE_SERVING_RAIL_PLANT_CLEARANCE,
)
from spatial_benchmark.dataset.cases.case_188_museum_freight_cart_tip_along_track.case import (
    CASE as MUSEUM_FREIGHT_CART_TIP_ALONG_TRACK,
)
from spatial_benchmark.dataset.cases.case_189_theater_panel_whole_sign.case import (
    CASE as THEATER_PANEL_WHOLE_SIGN,
)
from spatial_benchmark.dataset.cases.case_190_parallax_stripe_badges.case import (
    CASE as PARALLAX_STRIPE_BADGES,
)
from spatial_benchmark.dataset.cases.case_191_dock_reflected_loop.case import (
    CASE as DOCK_REFLECTED_LOOP,
)
from spatial_benchmark.dataset.cases.case_192_thin_lens_stencil_focus.case import (
    CASE as THIN_LENS_STENCIL_FOCUS,
)
from spatial_benchmark.dataset.cases.case_193_stereo_ring_dual_pier.case import (
    CASE as STEREO_RING_DUAL_PIER,
)
from spatial_benchmark.dataset.cases.case_194_rotating_display_width.case import (
    CASE as ROTATING_DISPLAY_WIDTH,
)
from spatial_benchmark.dataset.cases.case_195_folded_wall_projector.case import (
    CASE as FOLDED_WALL_PROJECTOR,
)
from spatial_benchmark.dataset.cases.case_196_pool_reflection_shadow_lintel.case import (
    CASE as POOL_REFLECTION_SHADOW_LINTEL,
)
from spatial_benchmark.dataset.cases.case_197_dual_light_bands_timing.case import (
    CASE as DUAL_LIGHT_BANDS_TIMING,
)
from spatial_benchmark.dataset.cases.case_198_atrium_cord_stud_clearance.case import (
    CASE as ATRIUM_CORD_STUD_CLEARANCE,
)
from spatial_benchmark.dataset.cases.case_199_gallery_paired_sliding_screens.case import (
    CASE as GALLERY_PAIRED_SLIDING_SCREENS,
)
from spatial_benchmark.dataset.cases.case_200_installation_cord_closed_rings.case import (
    CASE as INSTALLATION_CORD_CLOSED_RINGS,
)

CASES = {
    case.id: case
    for case in (
        GALLERY,
        LINKAGE,
        MIRRORS,
        EXHIBITION,
        CORRIDOR,
        SIGN_TRAY,
        WATERING,
        ARTS_CENTER,
        HOIST,
        RAIL,
        INSTRUMENTS,
        LIGHTING,
        GUEST_QUILT,
        PARK,
        SCENERY,
        ARCADE,
        READING,
        ENTRYWAY,
        SHADOW,
        RACK,
        SORTER,
        RAINWATER,
        GANTRY,
        PRINT_JIG,
        SCREEN,
        RAIN_GARDEN,
        GARDEN,
        PATIO,
        PARTITION,
        PLINTH,
        CASING,
        PLANTER_DIP,
        POTTING_STAND,
        GRAVITY,
        BAKERY,
        POND,
        GREENHOUSE,
        PATIO_CORD,
        FIT,
        CALIBRATION_CASSETTE,
        CONTACT_DIE,
        HOOP_DISPLAY,
        RESIN_SECTIONS,
        ARC_TROLLEY,
        PRISM_CRADLE,
        PAVILION_SURVEY,
        TIDE_MARK_TROUGH,
        MOORING_PULL,
        PIER_SURFACE_TAPE,
        SCREW_LIFT_TABS,
        MILL_RAIL_TURNS,
        STAGE_SIGHTBANK,
        SHRINK_PRINT,
        CONSERVATION_CRADLE,
        PATTERN_STAND_BALANCE,
        RIBBON_EDGE,
        RAVINE_MARKER_BED,
        TRANSOM_GRILLES,
        OVERSPRAY_ORDER,
        HEADLAND_APPROACH,
        CERAMIC_SIGN_REFIT,
        MARKET_CANOPY_HUBS,
        BEACON_PHASE_EXHIBIT,
        SPECIMEN_HOOD,
        STONEYARD_STOPBOARDS,
        OPPOSED_SLEEVE_TRIAL_RODS,
        TENDER_CORDS,
        TERRACE_TAPER_ROLLER,
        NURSERY_SHADE_FRACTION,
        LAUNDRY_DOOR_SWING,
        GINKGO_TRELLIS,
        LIBRARY_BAY_LIDS,
        RIVER_BOARDWALK,
        PRINT_SHOP_CART,
        CAFE_SQUARE_RAIL,
        BICYCLE_COURT_PENNANT,
        MARKET_CONTACT_CHAIN,
        PARK_CAMERA_OBSCURA,
        WIDENED_KEYHOLE_SHELF_RELEASE,
        STENCIL_SHADOW,
        CROSSING_RAIL,
        INSPECTION_RACK,
        MOVING_LIGHT_SURVEY,
        ROTARY_MIRROR_GUARDS,
        STRIP_LIGHT_SHUTTERS,
        INDEXED_SLIDING_SHUTTER,
        ANAMORPHIC_FACADE,
        THREE_PLANE_RELAY,
        OBLIQUE_TIMED_SHUTTERS,
        INDEXING_SHUTTLE,
        CRESCENT_WAND,
        SUSPENDED_CRATE,
        COMPOUND_WEDGE_LIFT,
        THREE_AXIS_INSERTION,
        TWO_LINK_ACCESS_ARM,
        THREE_SEAT_GUARD,
        RETENTION_WALK,
        CISTERN_SUPPORT,
        SHARED_PLATE,
        QUARRY_TRENCH,
        TILE_CUSHIONS,
        BALLAST_SUPPORT,
        ARCHIVE_RETURN,
        CRATE_CORNER_TURN,
        SCANNER_GALLERY,
        COSTUME_RIBBON_MIRROR,
        COURTYARD_TREAD_ARC,
        FOLDED_TANK_CONNECTED_MATS,
        GALLERY_GLIMPSE_INTERVALS,
        OFF_AXIS_ROOF_GUTTERS,
        KEYED_KIOSK_AND_QUEUE_WING,
        ELBOW_SERVICE_CAPS,
        OFFSET_CRADLE_TURNOVER,
        RETRACTABLE_SHELF_CABLE,
        DRAWER_FRONT_CATCH,
        ARCHIVE_CASE_TURN_BAYS,
        TWO_SIDED_LOADING_CUT,
        SWEPT_CAMERA_SIGN_VISIBILITY,
        THREE_WAY_RAIL_DISTRIBUTOR,
        STAIRWELL_DROP_CHUTES,
        REMOVABLE_POND_WALKWAY,
        FOOTPRINTS_WASHED_THRESHOLDS,
        KEYED_ROTARY_CARRIER,
        DRAFTING_TRAMMEL,
        REFLECTION_RETURN_SHIELD,
        REED_SWING_ORDER,
        KEYED_LIFT_COLLARS,
        GEARED_PULLOUT_TRAYS,
        RACK_TILT_CARRIAGE,
        WASH_ARM_HOSE_SPAN,
        TWO_LAMP_YARD,
        TWO_MASKS_LIGHT_STRIP,
        RETURNING_MIRROR_BEAM,
        BLOCKED_WINDOW_BANNERS,
        MIRROR_TWO_LEGS_SLEEVE,
        MIRROR_WINDOW_HANDOFF,
        SLOPED_WINDOW_MAJORITY,
        REFLECTED_LABEL_DEPTH_RACK,
        OPPOSED_SHUTTER_DOUBLE_GLIMPSE,
        PERSPECTIVE_ORDER_EXCURSION,
        OPPOSED_REFRACTION_GRATES,
        STACKED_ARCHIVE_CROSSOVERS,
        DOUBLE_RELEASE_CAM_WINDOWS,
        REVERSIBLE_DUCT_CASSETTES,
        EITHER_ORDER_FINITE_REFLECTION,
        REVERSIBLE_SLOTTED_SCREEN,
        PILOT_REFLECTION_FOLDED_SHUTTERS,
        TWO_SHADOW_TIPS_HIDDEN_POST,
        TWO_AMBIGUOUS_CHANNELS_AND_HOOD,
        REGISTERED_PARALLAX_ORDER_REVERSAL,
        OPPOSITELY_CLIPPED_MASK_SHADOWS,
        RETURN_SCAN_DOUBLE_EXPOSURE,
        RATCHET_SLACK_SECOND_REACH,
        ORTHOGONAL_SLED_CROSSING,
        REVERSIBLE_HOT_ZONE_DWELL,
        DUAL_PHASE_LOCKOUT,
        CROSSING_GANTRY_PEAK_HAZARD,
        RAISED_PANS_SPLIT_SPOUT,
        TWO_LEVEL_DISJOINT_TROLLEY_ROUTES,
        BALLAST_TRAY_SUPPORT_AND_TORQUE,
        PAIRED_TRAYS_OVERFLOW_VOLUME,
        OPPOSED_HEADED_TRANSFER_RELEASE,
        SEPARATED_BRACES_LOADING_ANCHORS,
        SIX_SLOT_TRANSFER_LOCK_AND_LINTEL,
        GREEN_STAIR_REAR_EXIT,
        EMPTY_TRACK_PICKUP,
        HEIGHT_LIMITED_TAG_SIGHTINGS,
        LAMP_PIN_CALIBRATION_SHADE,
        BLIND_CASSETTE_RADIOGRAPHS,
        HANGING_SIGN_PAD_TRIANGLES,
        BOUNDED_QUARRY_LAYER,
        TANGENT_FLOOR_RAIL,
        STAGE_RETICLE_VISIBLE_WIDTH,
        LOADING_CAGE_CABLE_LIMITS,
        FILM_GATE_EPISODES,
        STRIKER_VANE_FIRST_HIT,
        FORK_LATCH_INTERSECTION,
        DOUBLE_CANOPY_GAP,
        COUNTER_GEAR_FIRST_WHITE,
        SPILLBOARD_RETURN_OVERPASS,
        CROSSED_RUNNER_FLOOR_CONTACTS,
        NURSERY_OPERATING_SPRAY_FOOTPRINT,
        IMMERSED_SLOT_RAY_SPLIT,
        TWO_SCREEN_WHOLE_STRIP_LIGHT,
        POTTING_CART_PITCHED_SUPPORT,
        ROWING_BASIN_CURRENT_LANDING,
        CAFE_SERVING_RAIL_PLANT_CLEARANCE,
        MUSEUM_FREIGHT_CART_TIP_ALONG_TRACK,
        THEATER_PANEL_WHOLE_SIGN,
        PARALLAX_STRIPE_BADGES,
        DOCK_REFLECTED_LOOP,
        THIN_LENS_STENCIL_FOCUS,
        STEREO_RING_DUAL_PIER,
        ROTATING_DISPLAY_WIDTH,
        FOLDED_WALL_PROJECTOR,
        POOL_REFLECTION_SHADOW_LINTEL,
        DUAL_LIGHT_BANDS_TIMING,
        ATRIUM_CORD_STUD_CLEARANCE,
        GALLERY_PAIRED_SLIDING_SCREENS,
        INSTALLATION_CORD_CLOSED_RINGS,
    )
}
BATCH_CASES = (FIT.id,)
STAGES = tuple(INDOOR_PRESETS)


def configuration(case_id: str) -> Record:
    return snapshot_config(CASES[case_id])
