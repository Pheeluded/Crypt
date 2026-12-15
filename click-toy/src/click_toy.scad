// Klick — 3D-printable fidget click toy
 // Variants:
 //   body + button  — two-part snap clicker with flexure hooks
 //   onepiece       — print-in-place frame + pad on flexure beams
 //
 // Units: mm  |  0.4 mm nozzle, PLA or PETG
 // Open in OpenSCAD → F6 → File → Export → STL
 //
 // Set part = "body" | "button" | "preview" | "onepiece"

part = "preview";

BODY_L = 56;
BODY_W = 34;
BODY_H = 22;
WALL = 2.6;
CORNER_R = 8;

BUTTON_D = 26;
BUTTON_TOP_H = 5;
STEM_D = 13;
STEM_H = 12;

FLEX_W = 4.5;
FLEX_T = 1.15;
CLEAR = 0.35;

$fn = 64;

module rounded_box(sx, sy, sz, r) {
  r2 = min(r, sx / 2 - 0.05, sy / 2 - 0.05);
  hull() {
    for (sx_s = [-1, 1], sy_s = [-1, 1])
      translate([sx_s * (sx / 2 - r2), sy_s * (sy / 2 - r2), 0])
        cylinder(r = r2, h = sz, center = true);
  }
}

module body() {
  difference() {
    rounded_box(BODY_L, BODY_W, BODY_H, CORNER_R);

    translate([0, 0, WALL / 2 + 0.2])
      rounded_box(BODY_L - 2 * WALL, BODY_W - 2 * WALL, BODY_H - WALL + 0.4, max(1.5, CORNER_R - WALL));

    translate([0, 0, BODY_H / 2])
      cylinder(d = BUTTON_D + 2 * CLEAR, h = WALL + 4, center = true);

    difference() {
      translate([0, 0, BODY_H / 2 - WALL - 0.4])
        cylinder(d = BUTTON_D + 3.6, h = 1.6, center = true);
      translate([0, 0, BODY_H / 2 - WALL - 0.4])
        cylinder(d = STEM_D + 4, h = 2.4, center = true);
    }

    // Shallow grip grooves (do not cut through)
    for (y_s = [-1, 1])
      translate([0, y_s * (BODY_W / 2 + 2.8), 1])
        rotate([0, 90, 0])
          cylinder(r = 4, h = BODY_L - 22, center = true);

    translate([0, 0, -BODY_H / 2 + 0.2])
      cube([20, 7, 0.5], center = true);
  }

  // Click ridges grow inward from the long walls (overlap into wall)
  ridge_z = -BODY_H / 2 + WALL + 6.5;
  inner_y = BODY_W / 2 - WALL;
  for (y_s = [-1, 1])
    translate([0, y_s * (inner_y - 2), ridge_z])
      cube([STEM_D + 4, 5, 1.4], center = true);

  // Guide rails from the floor
  for (x_s = [-1, 1])
    translate([x_s * (STEM_D / 2 + 2.6), 0, -BODY_H / 2 + WALL + 4])
      cube([1.8, 6, 9], center = true);
}

module button() {
  difference() {
    union() {
      cylinder(d = BUTTON_D, h = BUTTON_TOP_H, center = true);
      translate([0, 0, BUTTON_TOP_H / 2 + 0.35])
        cylinder(d = BUTTON_D - 2, h = 1, center = true);

      translate([0, 0, -BUTTON_TOP_H / 2 - STEM_H / 2 + 0.15])
        cylinder(d = STEM_D, h = STEM_H, center = true);

      // Retention collar (annulus overlapping stem)
      translate([0, 0, -BUTTON_TOP_H / 2 - 2.2])
        difference() {
          cylinder(d = STEM_D + 4.8, h = 1.5, center = true);
          cylinder(d = STEM_D - 2, h = 2, center = true);
        }

      arm_z = -BUTTON_TOP_H / 2 - 7;
      for (y_s = [-1, 1]) {
        translate([0, y_s * (STEM_D / 2 - 0.2), arm_z + 1])
          cube([FLEX_W, 4, 3.5], center = true);
        translate([0, y_s * (STEM_D / 2 + 3.5), arm_z])
          cube([FLEX_W, 7, FLEX_T], center = true);
        translate([0, y_s * (STEM_D / 2 + 6.6), arm_z + 0.8])
          cube([FLEX_W, 1.8, 1.8], center = true);
      }
    }

    for (x_s = [-1, 1])
      translate([x_s * (STEM_D / 2), 0, -BUTTON_TOP_H / 2 - STEM_H / 2])
        cube([2.2, 6, STEM_H + 1], center = true);

    translate([0, 0, BUTTON_TOP_H / 2 + 0.55])
      cylinder(d = 7.6, h = 1.2, center = true);
  }
}

module onepiece() {
  frame_l = 50;
  frame_w = 36;
  frame_t = 8;
  inner_l = 34;
  inner_w = 22;
  pad_d = 16;
  beam_t = 1.0;
  beam_w = 3.2;

  difference() {
    union() {
      difference() {
        rounded_box(frame_l, frame_w, frame_t, 6);
        rounded_box(inner_l, inner_w, frame_t + 2, 3);
      }

      // Pad + beams + detent bumps
      difference() {
        union() {
          cylinder(d = pad_d, h = frame_t - 0.4, center = true);
          for (ang = [45, 135, 225, 315]) {
            rotate([0, 0, ang])
              translate([pad_d / 2 + 5, 0, 0])
                cube([11, beam_w, beam_t], center = true);
            rotate([0, 0, ang])
              translate([inner_l / 2 - 1.5, 0, 0])
                cube([4, beam_w + 0.6, beam_t + 0.4], center = true);
          }
          for (x_s = [-1, 1])
            translate([x_s * (pad_d / 2 + 0.2), 0, 0])
              cube([1.4, 4, frame_t - 1], center = true);
        }
        translate([0, 0, (frame_t - 0.4) / 2 + 0.2])
          cylinder(d = 7, h = 1.2, center = true);
      }

      // Frame ridges
      for (x_s = [-1, 1])
        translate([x_s * (inner_l / 2 - 0.4), 0, 0])
          cube([1.2, 5, 2], center = true);
    }

    for (y_s = [-1, 1])
      translate([0, y_s * (frame_w / 2 + 3.2), 0])
        rotate([0, 90, 0])
          cylinder(r = 5, h = frame_l - 16, center = true);
  }
}

if (part == "body")
  body();
else if (part == "button")
  button();
else if (part == "onepiece")
  onepiece();
else {
  body();
  color("DeepSkyBlue", 0.85)
    translate([0, 0, BODY_H / 2 - BUTTON_TOP_H / 2 + 1])
      button();
}
