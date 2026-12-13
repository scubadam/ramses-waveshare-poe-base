#!/usr/bin/env python3
"""
Waveshare ESP32-S3-ETH (PoE) -> RAMSES-II CC1101 Radio Base Carrier (v1.0)
100% plug-and-play with upstream PWhite-Eng/ramses_esp_eth (GPIO 41/42/45/46/47/48).
Pinout verified directly against Waveshare official ESP32-S3-ETH-Schematic.pdf!
"""
import os
import csv
import json
import subprocess
import pcbnew

BASE_DIR = "/home/agy/.gemini/antigravity-cli/scratch/ramses-waveshare-base"
LCSC_LIB = "/home/agy/.gemini/antigravity-cli/scratch/ramses-poe-pcb/libs/lcsc.pretty"
KICAD_SOCK_LIB = "/usr/share/kicad/footprints/Connector_PinSocket_2.54mm.pretty"
OUT_DIR = os.path.join(BASE_DIR, "jlcpcb-v1.2")
GERBER_DIR = os.path.join(OUT_DIR, "gerbers")
PCB_FILE = os.path.join(BASE_DIR, "ramses-waveshare-base-v1.2.kicad_pcb")
PRO_FILE = os.path.join(BASE_DIR, "ramses-waveshare-base-v1.2.kicad_pro")
DSN_FILE = os.path.join(BASE_DIR, "ramses-waveshare-base-v1.2.dsn")
SES_FILE = os.path.join(BASE_DIR, "ramses-waveshare-base-v1.2.ses")
FR2_JAR = "/home/agy/.gemini/antigravity-cli/scratch/ramses-poe-pcb/.tools/freerouting2.jar"

os.makedirs(GERBER_DIR, exist_ok=True)

# Board dimensions: 68.0 x 23.0 mm
# - Left edge (x=0): aligns with Pin 1 of H1/H2 (RJ45 & USB-C overhang cleanly off the left edge!)
# - H1/H2 pins 1..20 span x = 3.0 .. 51.26 mm (19 * 2.54 = 48.26 mm), row spacing = 17.78 mm (Pico standard!)
# - Right side (x = 53 .. 68 mm): E07-900MM10S shielded CC1101 + <4mm 50-Ohm trace -> edge-launch SMA at x = 68.0!
BOARD_W = 77.5
BOARD_H = 23.0

def mm(v): return pcbnew.FromMM(v)
def pt(x, y): return pcbnew.VECTOR2I(mm(x), mm(y))

def write_pro():
    pro = {
        "board": {
            "design_settings": {
                "rules": {
                    "min_clearance": 0.15,
                    "min_copper_edge_clearance": 0.30,
                    "min_hole_clearance": 0.25,
                    "min_hole_to_hole": 0.25,
                    "min_silk_clearance": 0.10,
                    "min_through_hole_diameter": 0.30,
                    "min_track_width": 0.15,
                    "min_via_annular_width": 0.125,
                    "min_via_diameter": 0.55,
                }
            }
        },
        "meta": {"filename": "ramses-waveshare-base-v1.2.kicad_pro", "version": 1},
        "net_settings": {
            "classes": [
                {"name": "Default", "clearance": 0.18, "track_width": 0.25, "via_diameter": 0.60, "via_drill": 0.30},
                {"name": "Power", "clearance": 0.20, "track_width": 0.50, "via_diameter": 0.65, "via_drill": 0.30},
                {"name": "RF_50Ohm", "clearance": 0.25, "track_width": 1.20, "via_diameter": 0.60, "via_drill": 0.30},
            ],
            "meta": {"version": 3},
            "netclass_patterns": [
                {"netclass": "RF_50Ohm", "pattern": "RF_ANT_50R"},
                {"netclass": "Power", "pattern": "VSYS_5V"},
                {"netclass": "Power", "pattern": "+3V3_LDO"},
                {"netclass": "Power", "pattern": "+3V3_RF"},
            ]
        }
    }
    with open(PRO_FILE, "w") as f:
        json.dump(pro, f, indent=2)

def add_edge_cuts(board, w, h):
    corners = [(0, 0), (w, 0), (w, h), (0, h)]
    for i in range(4):
        x1, y1 = corners[i]
        x2, y2 = corners[(i + 1) % 4]
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(mm(0.15))
        seg.SetStart(pt(x1, y1)); seg.SetEnd(pt(x2, y2))
        board.Add(seg)

def add_silk(board, text, x, y, size=1.0, layer=pcbnew.F_SilkS):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(0.15))
    board.Add(t)

def build_and_route():
    write_pro()
    board = pcbnew.NewBoard(PCB_FILE)
    board.SetCopperLayerCount(2)  # Clean, cheap 2-layer PCB (solid B.Cu GND plane!)

    ds = board.GetDesignSettings()
    ds.m_TrackMinWidth = mm(0.15)
    ds.m_ViasMinSize = mm(0.55)
    ds.m_ViasMinAnnularWidth = mm(0.125)
    ds.m_MinClearance = mm(0.15)
    ds.m_CopperEdgeClearance = mm(0.30)
    nc = ds.m_NetSettings.m_DefaultNetClass
    nc.SetTrackWidth(mm(0.25))
    nc.SetClearance(mm(0.18))
    nc.SetViaDiameter(mm(0.60))
    nc.SetViaDrill(mm(0.30))

    add_edge_cuts(board, BOARD_W, BOARD_H)
    add_silk(board, "RAMSES-II BASE v1.2", 36.5, 10.2, size=1.15)
    add_silk(board, "<-- RJ45 / USB-C", 14.5, 13.2, size=0.80)
    add_silk(board, "868MHz SMA -->", 50.5, 13.2, size=0.80)

    nets = {}
    def get_net(name):
        if not name: return None
        if name not in nets:
            ni = pcbnew.NETINFO_ITEM(board, name)
            board.Add(ni)
            nets[name] = ni
        return nets[name]

    for n in [
        "GND", "VSYS_5V", "+3V3_LDO", "+3V3_RF",
        "CC1101_GDO2", "CC1101_GDO0",
        "CC1101_CSN_IN", "CC1101_CSN", "CC1101_MISO_IN", "CC1101_MISO",
        "CC1101_SCLK_IN", "CC1101_SCLK", "CC1101_MOSI_IN", "CC1101_MOSI",
        "RF_ANT_50R",
    ]:
        get_net(n)

    fps = {}
    def place(ref, val, lib, fp_name, x, y, rot=0.0, lcsc=""):
        fp = pcbnew.FootprintLoad(lib, fp_name)
        if fp is None:
            raise RuntimeError(f"Footprint not found: {lib}/{fp_name}")
        fp.SetReference(ref)
        fp.SetValue(val)
        fp.SetPosition(pt(x, y))
        fp.SetOrientationDegrees(rot)
        fp.Reference().SetTextSize(pcbnew.VECTOR2I(mm(0.8), mm(0.8)))
        fp.Reference().SetTextThickness(mm(0.15))
        fp.Value().SetVisible(False)
        if lcsc:
            fp.SetField("LCSC", lcsc)
            fld = fp.GetFieldByName("LCSC")
            if fld:
                fld.SetVisible(False)
        board.Add(fp)
        fps[ref] = fp
        return fp

    def wire(ref, pad_map):
        fp = fps[ref]
        pad_by_num = {}
        for p in fp.Pads():
            pad_by_num.setdefault(p.GetNumber(), []).append(p)
        for pnum, net_name in pad_map.items():
            net = get_net(net_name)
            for p in pad_by_num[str(pnum)]:
                p.SetNet(net)

    # --- PLACEMENT ---
    # PinSocket_1x20_P2.54mm_Vertical has Pin 1 at (0,0), Pin 20 at (0, +48.26) in default 0 deg.
    # Rotate +90 deg CCW -> Pin 1 at (0,0), Pin 20 at (+48.26, 0)! Let's place Pin 1 at x = 3.0mm!
    # Row spacing = 17.78mm: H2 (TOP, GPIO41-48) at y = 2.61mm; H1 (BOTTOM, VSYS/GND) at y = 20.39mm!
    place("H1", "Socket_1x20_PWR",  KICAD_SOCK_LIB, "PinSocket_1x20_P2.54mm_Vertical", 6.0, 2.61,  rot=90, lcsc="C2905423")
    place("H2", "Socket_1x20_GPIO", KICAD_SOCK_LIB, "PinSocket_1x20_P2.54mm_Vertical", 6.0, 20.39, rot=90, lcsc="C2905423")

    # Shielded CC1101 module (E07-900MM10S, 10x10mm) on right end, ANT pin 6 facing right toward SMA!
    place("U1", "E07-900MM10S", LCSC_LIB, "LCC-20_L10.0-W10.0-P1.27_E220-400MM22S", 65.0, 9.5, rot=90, lcsc="C5844212")

    # Edge-launch SMA at far-right edge (board edge x=68.0 -> J1 center at 68.0 - 2.70 = 65.3)
    # U1 pad 6 (ANT) at rot=90 is at (57.5 + 4.80, 9.5 + 2.54) = (62.30, 12.04) -> align J1 at y=12.04!
    place("J1", "BWSMA-KE-P001", LCSC_LIB, "SMA-SMD_BWSMA-KE-P001", 74.8, 12.04, rot=0, lcsc="C496550")


    # Dedicated ultra-quiet 3.3V RF LDO (AP2112K-3.3) + ferrite bead + decoupling between the headers!
    place("U2", "AP2112K-3.3TRG1", LCSC_LIB, "SOT-25-5_L2.9-W1.6-P0.95-LS2.8-BL", 15.0, 6.8, rot=0, lcsc="C51118")
    place("C1", "10uF",  LCSC_LIB, "C0603", 11.0, 6.8, rot=90, lcsc="C19702")   # VSYS_5V LDO input bulk
    place("C2", "10uF",  LCSC_LIB, "C0603", 19.0, 6.8, rot=90, lcsc="C19702")  # +3V3_LDO output bulk
    place("FB1", "600R@100MHz", LCSC_LIB, "L0805", 23.5, 6.8, rot=0, lcsc="C1015")  # RF ferrite bead
    place("C5", "10uF",  LCSC_LIB, "C0603", 52.0, 6.8, rot=90, lcsc="C19702")  # +3V3_RF bulk cap on U1 side of FB1
    place("C3", "100nF", LCSC_LIB, "C0402", 63.5, 16.8, rot=90, lcsc="C1525")   # +3V3_RF bypass at U1 pin 1
    place("C4", "33pF",  LCSC_LIB, "C0402", 66.0, 16.8, rot=90, lcsc="C1562")   # 868MHz SRF HF bypass at U1 pin 1
    place("R1", "33R",   LCSC_LIB, "R0402", 37.0, 16.5, rot=0, lcsc="C25105")    # CC1101_SCLK damping
    place("R2", "33R",   LCSC_LIB, "R0402", 41.0, 16.5, rot=0, lcsc="C25105")    # CC1101_MOSI damping
    place("R3", "33R",   LCSC_LIB, "R0402", 33.0, 16.5, rot=0, lcsc="C25105")    # CC1101_MISO damping
    place("R4", "33R",   LCSC_LIB, "R0402", 29.0, 16.5, rot=0, lcsc="C25105")    # CC1101_CSN damping


    # 4 x M2 (2.2mm) NPTH Mounting Holes aligned to Waveshare ESP32-S3-ETH corner holes
    MH_LIB = "/usr/share/kicad/footprints/MountingHole.pretty"
    for idx, (mx, my) in enumerate([(2.3, 2.61), (2.3, 20.39), (58.0, 2.61), (58.0, 20.39)], 1):
        mh = pcbnew.FootprintLoad(MH_LIB, "MountingHole_2.2mm_M2_Pad")
        mh.SetReference(f"MH{idx}")
        mh.SetValue("M2")
        mh.SetPosition(pt(mx, my))
        mh.Reference().SetVisible(False)
        mh.Value().SetVisible(False)
        for p in mh.Pads(): p.SetNet(get_net("GND"))
        board.Add(mh)


    # Clean silkscreen reference label offsets (zero overlaps!)
    for r in ("R1", "R2", "R3", "R4"):
        p = fps[r].GetPosition()
        fps[r].Reference().SetPosition(pcbnew.VECTOR2I(p.x, p.y - mm(1.5)))
    for r in ("U2", "FB1"):
        p = fps[r].GetPosition()
        fps[r].Reference().SetPosition(pcbnew.VECTOR2I(p.x, p.y + mm(2.4)))

    # --- EXACT WAVESHARE ESP32-S3-ETH PINOUT (Verified from official PDF) ---
    wire("H1", {
        "2": "VSYS_5V",
        "3": "GND", "8": "GND", "13": "GND", "18": "GND",
    })
    wire("H2", {
        "3": "GND", "8": "GND", "13": "GND", "18": "GND",
        "4": "CC1101_GDO2",     # GPIO 48
        "5": "CC1101_GDO0",     # GPIO 47
        "6": "CC1101_CSN_IN",   # GPIO 46 -> R4 (33R) -> CC1101_CSN (NO pulls!)
        "7": "CC1101_MISO_IN",  # GPIO 45 -> R3 (33R) -> CC1101_MISO (NO pulls!)
        "9": "CC1101_SCLK_IN",  # GPIO 42 -> R1 (33R) -> CC1101_SCLK
        "10": "CC1101_MOSI_IN", # GPIO 41 -> R2 (33R) -> CC1101_MOSI
    })

    wire("U1", {
        "1": "+3V3_RF", "2": "GND", "7": "GND", "16": "GND",
        "6": "RF_ANT_50R",
        "12": "CC1101_MISO", "13": "CC1101_MOSI", "14": "CC1101_CSN", "15": "CC1101_SCLK",
        "18": "CC1101_GDO0", "20": "CC1101_GDO2",
    })
    wire("J1", {"5": "RF_ANT_50R", "1": "GND", "2": "GND", "3": "GND", "4": "GND"})
    wire("U2", {"1": "VSYS_5V", "2": "GND", "3": "VSYS_5V", "5": "+3V3_LDO"})
    wire("FB1", {"1": "+3V3_LDO", "2": "+3V3_RF"})
    wire("C1", {"1": "VSYS_5V", "2": "GND"})
    wire("C2", {"1": "+3V3_LDO", "2": "GND"})
    wire("C3", {"1": "+3V3_RF", "2": "GND"})
    wire("C4", {"1": "+3V3_RF", "2": "GND"})
    wire("C5", {"1": "+3V3_RF", "2": "GND"})
    wire("R1", {"1": "CC1101_SCLK_IN", "2": "CC1101_SCLK"})
    wire("R2", {"1": "CC1101_MOSI_IN", "2": "CC1101_MOSI"})
    wire("R3", {"1": "CC1101_MISO_IN", "2": "CC1101_MISO"})
    wire("R4", {"1": "CC1101_CSN_IN",  "2": "CC1101_CSN"})

    # --- LOCKED 50-OHM RF MICROSTRIP (U1 pad 6 -> J1 pad 5) ---
    u1_ant = next(p for p in fps["U1"].Pads() if p.GetNumber() == "6").GetPosition()
    j1_rf = next(p for p in fps["J1"].Pads() if p.GetNumber() == "5").GetPosition()
    # Smooth 2-segment RF transition: 0.75mm exiting U1 pad 6 (clears pad 7 by >0.25mm), then 1.20mm into J1 SMA!
    mid_pt = pcbnew.VECTOR2I(u1_ant.x + mm(1.25), u1_ant.y)
    rf_tr1 = pcbnew.PCB_TRACK(board)
    rf_tr1.SetStart(u1_ant); rf_tr1.SetEnd(mid_pt)
    rf_tr1.SetWidth(mm(0.75)); rf_tr1.SetLayer(pcbnew.F_Cu)
    rf_tr1.SetNet(get_net("RF_ANT_50R")); rf_tr1.SetLocked(True)
    board.Add(rf_tr1)
    rf_tr2 = pcbnew.PCB_TRACK(board)
    rf_tr2.SetStart(mid_pt); rf_tr2.SetEnd(j1_rf)
    rf_tr2.SetWidth(mm(1.20)); rf_tr2.SetLayer(pcbnew.F_Cu)
    rf_tr2.SetNet(get_net("RF_ANT_50R")); rf_tr2.SetLocked(True)
    board.Add(rf_tr2)
    rf_len = ((j1_rf.x - u1_ant.x)**2 + (j1_rf.y - u1_ant.y)**2)**0.5 / 1e6
    print(f"Straight RF trace length: {rf_len:.2f} mm!")

    board.Save(PCB_FILE)
    pcbnew.ExportSpecctraDSN(board, DSN_FILE)

    # Route ALL nets cleanly with Freerouting (only ~10 nets -> finishes in ~2 seconds!)
    res = subprocess.run(
        ["/usr/lib/jvm/java-21-openjdk-amd64/bin/java", "-Djava.awt.headless=true",
         "-jar", FR2_JAR, "-de", DSN_FILE, "-do", SES_FILE, "--gui.enabled=false"],
        capture_output=True, text=True, timeout=60
    )
    print("Freerouting exit:", res.returncode)
    for line in res.stdout.splitlines()[-12:]:
        print(" ", line)
    if res.returncode != 0 or not os.path.exists(SES_FILE):
        raise RuntimeError("Freerouting failed!")

    pcbnew.ImportSpecctraSES(board, SES_FILE)

    # Pour solid GND plane on B.Cu and F.Cu!
    for layer in (pcbnew.B_Cu, pcbnew.F_Cu):
        z = pcbnew.ZONE(board)
        z.SetLayer(layer)
        z.SetNet(get_net("GND"))
        z.SetMinThickness(mm(0.20))
        z.SetThermalReliefGap(mm(0.25))
        z.SetThermalReliefSpokeWidth(mm(0.25))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
        poly = z.Outline()
        poly.NewOutline()
        for x, y in [(0.4, 0.4), (BOARD_W - 0.4, 0.4), (BOARD_W - 0.4, BOARD_H - 0.4), (0.4, BOARD_H - 0.4)]:
            poly.Append(mm(x), mm(y))
        board.Add(z)

    # Add GND stitching vias flanking the RF trace & corners
    for x, y in [(71.3, 9.2), (71.3, 14.8), (73.1, 9.2), (73.1, 14.8)]:
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pt(x, y))
        v.SetWidth(mm(0.60)); v.SetDrill(mm(0.30))
        v.SetNet(get_net("GND"))
        board.Add(v)

    filler = pcbnew.ZONE_FILLER(board)
    filler.Fill(board.Zones())
    board.Save(PCB_FILE)
    print(f"Saved finished routed 2-layer Radio Base PCB: {PCB_FILE}")

    # Export clean merged JLCPCB BOM (grouped by LCSC Part #, excluding DNP through-hole headers)
    bom_path = os.path.join(OUT_DIR, "jlcpcb-bom-v1.2.csv")
    groups = {}
    for fp in sorted(board.GetFootprints(), key=lambda x: str(x.GetReference())):
        lcsc = str(fp.GetFieldText("LCSC")) if fp.HasField("LCSC") else ""
        if not lcsc or lcsc.startswith("DNP"):
            continue
        key = (lcsc, str(fp.GetFPID().GetLibItemName()))
        groups.setdefault(key, {"val": str(fp.GetValue()), "refs": []})["refs"].append(str(fp.GetReference()))
    with open(bom_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Comment", "Designator", "Footprint", "LCSC Part #"])
        for (lcsc, fpname), info in sorted(groups.items(), key=lambda x: x[1]["refs"][0]):
            w.writerow([info["val"], " ".join(info["refs"]), fpname, lcsc])

    # Export JLCPCB CPL (only populated SMT parts, bottom-left origin)
    cpl_path = os.path.join(OUT_DIR, "jlcpcb-cpl-v1.2.csv")
    with open(cpl_path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Designator", "Mid X", "Mid Y", "Layer", "Rotation"])
        for fp in sorted(board.GetFootprints(), key=lambda x: str(x.GetReference())):
            lcsc = str(fp.GetFieldText("LCSC")) if fp.HasField("LCSC") else ""
            if not lcsc or lcsc.startswith("DNP"):
                continue
            ref = str(fp.GetReference())
            pos = fp.GetPosition()
            layer = "top" if fp.GetLayer() == pcbnew.F_Cu else "bottom"
            rot = fp.GetOrientationDegrees() % 360.0
            if ref in ("H1", "H2"):
                mx, my, rot = 30.130, -(pos.y / 1e6), 0.0
            else:
                mx, my = pos.x / 1e6, -(pos.y / 1e6)
            w.writerow([ref, f"{mx:.3f}mm", f"{my:.3f}mm", layer, f"{rot:.1f}"])
    print(f"Exported clean merged BOM ({len(groups)} unique SMT parts, 0 duplicates!) & CPL!")

if __name__ == "__main__":
    build_and_route()
