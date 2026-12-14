// RAMSES-II Waveshare ESP32-S3-ETH + PoE Module (B) + Radio Base v1.2
// Snug, Vented Snap-Fit Enclosure (Parametric OpenSCAD)
// Status: UNTESTED / UNVERIFIED — awaiting physical PCB v1.2 arrival for fit check!

$fn = 36;

// --- Export selector: "both", "bottom", "top", "assembled" ---
part = "both";

// --- Dimensions (mm) ---
wall        = 2.0;
tol         = 0.4;     // per-side PCB fit clearance

// Radio Base v1.2 PCB
pcb_l       = 77.5;
pcb_w       = 23.0;
pcb_t       = 1.6;

// Waveshare ESP32-S3-ETH overhangs ~12.5mm left of Radio Base x=0 (RJ45 + USB-C bay)
rj45_bay_l  = 13.0;

// Vertical stack inside case (from inner floor z = 0)
standoff_h  = 4.2;     // clears ~3.2mm SMA bottom overhang + H1/H2 solder pins
header_h    = 8.5;     // KH-2.54FH-1X20P-H8.5 female headers (W5500 sits in this gap!)
ws_pcb_t    = 1.6;     // Waveshare ESP32-S3-ETH PCB thickness
poe_hat_h   = 16.5;    // Waveshare PoE Module (B) + headroom

// Derived inner & outer box dimensions
in_l        = rj45_bay_l + pcb_l + 2 * tol;
in_w        = pcb_w + 2 * tol;
in_h        = standoff_h + pcb_t + header_h + ws_pcb_t + poe_hat_h;

out_l       = in_l + 2 * wall;
out_w       = in_w + 2 * wall;
out_h       = in_h + 2 * wall;

// Radio Base PCB origin in case coordinates
pcb_x0      = wall + rj45_bay_l + tol;
pcb_y0      = wall + tol;
pcb_z0      = wall + standoff_h;

// Split height between bottom tray and snap-fit lid
// Split right above the Waveshare PCB so dropping the assembled stack in is effortless!
split_z     = pcb_z0 + pcb_t + header_h + ws_pcb_t + 2.0;

// M2 mounting holes on Radio Base v1.2 (aligned to Waveshare ESP32-S3-ETH 4 corners)
m2_holes = [
    [pcb_x0 + 2.3,  pcb_y0 + 2.61],
    [pcb_x0 + 2.3,  pcb_y0 + 20.39],
    [pcb_x0 + 58.0, pcb_y0 + 2.61],
    [pcb_x0 + 58.0, pcb_y0 + 20.39]
];

// SMA center on right wall
sma_y       = pcb_y0 + 12.04;
sma_z       = pcb_z0 + pcb_t / 2;
sma_d       = 6.8;     // clears 6.35mm SMA barrel thread

module rounded_box(l, w, h, r=2.0) {
    hull() {
        for (x = [r, l - r], y = [r, w - r])
            translate([x, y, 0]) cylinder(r=r, h=h);
    }
}

module bottom_tray() {
    difference() {
        union() {
            // Outer shell up to split_z
            rounded_box(out_l, out_w, split_z, r=2.2);
        }

        // Hollow inner cavity
        translate([wall, wall, wall])
            rounded_box(in_l, in_w, split_z, r=1.0);

        // --- LEFT WALL CUTOUTS (RJ45 + USB-C) ---
        // USB-C port (on underside of Waveshare, right below RJ45)
        usbc_w = 10.2;
        usbc_h = 5.0;
        usbc_z = pcb_z0 + pcb_t + header_h - 4.4;
        translate([-1, (out_w - usbc_w)/2, usbc_z])
            cube([wall + 2, usbc_w, usbc_h]);

        // RJ45 cutout (starts at top of Waveshare PCB, extends into lid)
        rj45_w = 16.4;
        rj45_z = pcb_z0 + pcb_t + header_h + ws_pcb_t - 0.5;
        translate([-1, (out_w - rj45_w)/2, rj45_z])
            cube([wall + 2, rj45_w, 20]);

        // --- RIGHT WALL CUTOUT (SMA barrel U-slot for easy drop-in!) ---
        translate([out_l - wall - 1, sma_y, sma_z])
            rotate([0, 90, 0]) cylinder(d=sma_d, h=wall + 2);
        translate([out_l - wall - 1, sma_y - sma_d/2, sma_z])
            cube([wall + 2, sma_d, split_z]);

        // --- W5500 THERMAL INTAKE VENTS (Bottom floor + both sides between PCBs) ---
        // W5500 sits on underside of Waveshare around x_pcb = 16..38mm
        for (x = [pcb_x0 + 16 : 4.5 : pcb_x0 + 40]) {
            // Bottom floor vent slots (cool intake under Radio Base)
            translate([x, wall + 4.5, -1])
                cube([2.2, in_w - 9.0, wall + 2]);
            // Side wall intake slots right at W5500 height (between Radio Base and Waveshare)
            translate([x, -1, pcb_z0 + pcb_t + 1.8])
                cube([2.2, wall + 2, 5.5]);
            translate([x, out_w - wall - 1, pcb_z0 + pcb_t + 1.8])
                cube([2.2, wall + 2, 5.5]);
        }

        // --- M2 bottom screw pass-through + 1.0mm countersink (leaves 1.0mm solid floor > 0.8mm) ---
        for (p = m2_holes) {
            translate([p[0], p[1], -1]) cylinder(d=2.3, h=wall + standoff_h + 2);
            translate([p[0], p[1], -0.1]) cylinder(d=4.4, h=1.0);
        }
    }

    // --- 4 x Integrated 4.2mm M2 Standoffs (4.8mm OD -> 1.25mm wall, clears SMA & header pins) ---
    for (p = m2_holes) {
        difference() {
            translate([p[0], p[1], wall])
                cylinder(d=4.8, h=standoff_h);
            translate([p[0], p[1], wall - 0.5])
                cylinder(d=2.3, h=standoff_h + 1);
        }
    }

    // Small support ledge at far-right under SMA corner (keeps PCB level when tightening antenna!)
    translate([out_l - wall - 4.0, wall, wall])
        cube([4.0, 4.0, standoff_h]);
    translate([out_l - wall - 4.0, out_w - wall - 4.0, wall])
        cube([4.0, 4.0, standoff_h]);
}

module top_lid() {
    lid_h = out_h - split_z;
    lip_h = 3.0;
    lip_t = 1.2;
    lip_gap = 0.25;

    difference() {
        union() {
            // 1. Hollow outer lid shell
            difference() {
                translate([0, 0, split_z])
                    rounded_box(out_l, out_w, lid_h, r=2.2);
                translate([wall, wall, split_z - 0.5])
                    rounded_box(in_l, in_w, lid_h - wall + 0.5, r=1.0);
            }

            // 2. Solid inner snap-fit lip fused cleanly into the lid wall (overlaps wall by 0.6mm at split_z..split_z+2.0)
            translate([wall + lip_gap, wall + lip_gap, split_z - lip_h])
                difference() {
                    rounded_box(in_l - 2*lip_gap, in_w - 2*lip_gap, lip_h + 2.0, r=1.0);
                    translate([lip_t, lip_t, -0.5])
                        rounded_box(in_l - 2*lip_gap - 2*lip_t, in_w - 2*lip_gap - 2*lip_t, lip_h + 3.0, r=0.6);
                }
            // Stepped collar bridging the 0.25mm lip_gap solidly into the outer lid wall
            translate([wall - 0.4, wall - 0.4, split_z])
                difference() {
                    rounded_box(in_l + 0.8, in_w + 0.8, 2.0, r=1.2);
                    translate([lip_gap + lip_t + 0.4, lip_gap + lip_t + 0.4, -0.5])
                        rounded_box(in_l - 2*lip_gap - 2*lip_t, in_w - 2*lip_gap - 2*lip_t, 3.0, r=0.6);
                }

            // 3. SMA top-closing bridge fused solidly into the right outer wall (+1.5mm vertical overlap!)
            translate([out_l - wall, sma_y - sma_d/2 + 0.15, sma_z + sma_d/2 - 0.2])
                cube([wall, sma_d - 0.3, split_z - (sma_z + sma_d/2 - 0.2) + 1.5]);
        }

        // --- LEFT WALL: RJ45 upper clearance cutout ---
        rj45_w = 16.4;
        rj45_top = pcb_z0 + pcb_t + header_h + ws_pcb_t + 14.2;
        translate([-1, (out_w - rj45_w)/2, split_z - lip_h - 1])
            cube([wall + lip_t + 3, rj45_w, rj45_top - (split_z - lip_h - 1)]);

        // --- RIGHT WALL: Cleanly remove inner lip across SMA width (no <0.8mm sliver!) ---
        translate([out_l - wall - lip_gap - lip_t - 0.5, sma_y - sma_d/2 - 0.5, split_z - lip_h - 1])
            cube([lip_t + lip_gap + 0.5, sma_d + 1.0, lip_h + 3.0]);

        // --- POE MODULE (B) TOP EXHAUST VENTS (chimney convection right over PoE transformer & caps!) ---
        for (x = [wall + 15 : 4.5 : wall + 58]) {
            translate([x, wall + 3.5, out_h - wall - 1])
                cube([2.2, in_w - 7.0, wall + 2]);
        }
        // Upper side exhaust slots along PoE HAT height
        for (x = [wall + 15 : 4.5 : wall + 55]) {
            translate([x, -1, out_h - wall - 6.5])
                cube([2.2, wall + 2, 4.5]);
            translate([x, out_w - wall - 1, out_h - wall - 6.5])
                cube([2.2, wall + 2, 4.5]);
        }
    }
}

if (part == "bottom") {
    bottom_tray();
} else if (part == "top") {
    // Flip lid upside down for support-free 3D printing!
    translate([0, out_w, out_h]) rotate([180, 0, 0]) top_lid();
} else if (part == "assembled") {
    color("#2c3e50") bottom_tray();
    color("#34495e", 0.75) translate([0, 0, 2]) top_lid();
} else {
    bottom_tray();
    translate([0, out_w + 8, out_h]) rotate([180, 0, 0]) top_lid();
}
