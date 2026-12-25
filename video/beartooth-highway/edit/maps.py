"""Dark relief basemaps (Mapzen terrain tiles + Natural Earth) and animated map scenes."""
import functools
import json
import math
import os

import cv2
import numpy as np
from PIL import Image

from engine import (ASSETS, BLACK, FPS, H, RED, W, WHITE, YELLOW, clamp, ease_back, ease_io, ease_out, lerp, over, prog,
                    rounded_rect_sprite, text_sprite)
from gfx import Base

MAPDIR = os.path.join(ASSETS, "map")
COORDS = {
    # Wyoming
    "laramie": (-105.591, 41.311), "cheyenne": (-104.820, 41.140), "rawlins": (-107.239, 41.791),
    "sinclair": (-107.112, 41.780), "walcott": (-106.848, 41.762), "arlington": (-106.209, 41.595),
    "elk_mtn": (-106.5375, 41.6355), "elk_town": (-106.413, 41.688), "medicine_bow": (-106.204, 41.899),
    "rock_river": (-105.974, 41.738), "hanna": (-106.564, 41.870), "bosler": (-105.697, 41.576),
    "wamsutter": (-107.979, 41.671), "rock_springs": (-109.203, 41.588), "wagonhound": (-106.30, 41.62),
    "summit": (-105.437, 41.246), "casper": (-106.313, 42.867), "evanston": (-110.963, 41.268),
    # US
    "sf": (-122.419, 37.775), "nyc": (-74.006, 40.713), "dc": (-77.037, 38.895), "chicago": (-87.630, 41.878),
    "omaha": (-95.934, 41.257), "salt_lake": (-111.891, 40.761), "reno": (-119.813, 39.530),
    "teaneck": (-74.016, 40.888), "denver": (-104.990, 39.739),
    # Cumberland Gap
    "gap": (-83.6737, 36.6041), "middlesboro": (-83.7166, 36.6084), "cg_town": (-83.6655, 36.5948),
    "pinnacle": (-83.6609, 36.6082), "harrogate": (-83.6569, 36.5823), "gap_cave": (-83.6698, 36.6027),
    "pineville": (-83.6950, 36.7620), "flat_lick": (-83.7650, 36.8240), "hazel_patch": (-84.1240, 37.2050),
    "rockcastle": (-84.2000, 37.3700), "boonesborough": (-84.2650, 37.9010), "harrodsburg": (-84.8433, 37.7623),
    "lexington": (-84.5037, 38.0406), "knoxville": (-83.9207, 35.9606), "louisville": (-85.7585, 38.2527),
    "powell_valley": (-82.9400, 36.7100), "cincinnati": (-84.5120, 39.1031), "columbus": (-82.9988, 39.9612),
    "detroit": (-83.0458, 42.3314), "atlanta": (-84.3880, 33.7490), "daytona": (-81.0228, 29.2108),
    "miami": (-80.1918, 25.7617), "jacksonville": (-81.6557, 30.3322), "new_orleans": (-90.0715, 29.9511),
    "philadelphia": (-75.1652, 39.9526), "richmond": (-77.4360, 37.5407), "st_louis": (-90.1994, 38.6270),
    "pittsburgh": (-79.9959, 40.4406), "charleston": (-79.9311, 32.7765), "boston": (-71.0589, 42.3601),
    "chattanooga": (-85.3097, 35.0456), "ewing": (-83.4335, 36.6365),
    # Donner Pass
    "tunnel6": (-120.3196, 39.3166), "donner_lake": (-120.2668, 39.3236), "truckee": (-120.1833, 39.3280),
    "cisco": (-120.5450, 39.3080), "norden": (-120.3570, 39.3200), "yuba_gap": (-120.6160, 39.3220),
    "china_wall": (-120.3135, 39.3178), "summit_camp": (-120.3240, 39.3150), "sacramento": (-121.4944, 38.5816),
    "reno": (-119.8138, 39.5296), "promontory": (-112.5510, 41.6180), "ogden": (-111.9738, 41.2230),
    "winnemucca": (-117.7357, 40.9730), "elko": (-115.7631, 40.8324), "cheyenne": (-104.8202, 41.1400),
    "north_platte": (-100.7654, 41.1403), "council_bluffs": (-95.8608, 41.2619), "colfax": (-120.9530, 39.1007),
    "emigrant_gap": (-120.6688, 39.2963), "hongkong": (114.1694, 22.3193), "taishan": (112.7940, 22.2520),
    "dutch_flat": (-120.8380, 39.2060),
    # Atlantic Avenue (street points from NYC street centerlines)
    "furman": (-74.000192, 40.691905), "columbia": (-73.999514, 40.69166), "hicks": (-73.997771, 40.691203),
    "henry": (-73.996234, 40.690766), "clinton": (-73.994362, 40.690248), "court": (-73.992365, 40.689698),
    "boerum": (-73.990708, 40.689145), "smith": (-73.989169, 40.688624), "bond": (-73.984831, 40.686938),
    "flatbush": (-73.977459, 40.684061), "borough_hall": (-73.9899, 40.6928), "pier_bk": (-74.0012, 40.6922),
    "whitehall": (-74.0129, 40.7013), "brooklyn_ctr": (-73.985, 40.690), "hunters_point": (-73.9552, 40.7425),
    "red_hook": (-74.0090, 40.6760), "flatbush_home": (-73.9590, 40.6430), "pratt": (-73.9634, 40.6911),
    "east_ny": (-73.8960, 40.6780), "jamaica": (-73.8080, 40.7020), "hicksville": (-73.5251, 40.7684),
    "ronkonkoma": (-73.1123, 40.8087), "riverhead": (-72.6622, 40.9170), "greenport": (-72.3593, 41.1034),
    "stonington": (-71.9059, 41.3359), "providence": (-71.4128, 41.8240), "albany": (-73.7562, 42.6526),
    "new_haven": (-72.9279, 41.3083), "hartford": (-72.6851, 41.7637), "springfield": (-72.5898, 42.1015),
    "worcester": (-71.8023, 42.2626), "manhattan": (-73.9857, 40.7484), "bridgeport": (-73.1952, 41.1792),
    # Highway 87 (Texas Gulf coast)
    "h8_sabine": (-93.8746, 29.7344), "h8_high": (-94.3902, 29.5627), "h8_searim": (-94.0470, 29.6710),
    "h8_portarthur": (-93.9399, 29.8850), "h8_galveston": (-94.7977, 29.3013), "h8_houston": (-95.3698, 29.7604),
    "h8_beaumont": (-94.1266, 30.0802), "h8_bolivar": (-94.7580, 29.3655), "h8_crystal": (-94.6316, 29.4558),
    "h8_gilchrist": (-94.4790, 29.5180), "h8_neworleans": (-90.0715, 29.9511), "h8_closed_e": (-94.079, 29.666),
    "h8_closed_w": (-94.388, 29.550), "h8_mcfaddin": (-94.20, 29.66), "h8_lng": (-93.905, 29.775),
    "h8_split": (-93.887, 29.738), "h8_lake_charles": (-93.2174, 30.2266),
    "h7_santacruz": (-122.0308, 36.9741), "h7_losgatos": (-121.9746, 37.2266), "h7_summit": (-121.9851, 37.1455),
    "h7_laurel": (-121.9750, 37.1042), "h7_vs": (-121.9876, 37.1475), "h7_glenwood": (-121.9765, 37.1175),
    "h7_sanjose": (-121.8863, 37.3382), "h7_sf": (-122.4194, 37.7749), "h7_scotts": (-122.0147, 37.0511),
    "h7_boulder": (-122.1222, 37.1261), "h7_epic": (-121.883, 37.040), "h7_lexington": (-121.9895, 37.2012),
    "vc_cross": (-97.17744, 32.73095), "vc_handley": (-97.2122, 32.7398), "vc_arlington": (-97.1081, 32.7357),
    "vc_fw": (-97.3308, 32.7555), "vc_dallas": (-96.7970, 32.7767), "vc_denton": (-97.1331, 33.2148),
    "vc_stadium": (-97.0929, 32.7473), "vc_dam": (-97.1985, 32.7180), "vc_stl": (-90.1994, 38.6270),
    "vc_sedalia": (-93.2283, 38.7045), "vc_parsons": (-95.2611, 37.3403), "vc_kiowa": (-104.4084, 39.7525),
    "vc_austin": (-97.7431, 30.2672), "vc_galveston": (-94.7977, 29.3013), "vc_marshall": (-94.3674, 32.5449),
    # Eisenhower Tunnel (I-70, Colorado)
    "eh_denver": (-104.9903, 39.7392), "eh_eportal": (-105.9119, 39.6801), "eh_wportal": (-105.9436, 39.6787),
    "eh_pass": (-105.8794, 39.6636), "eh_ski": (-105.8977, 39.6801), "eh_abasin": (-105.8717, 39.6425),
    "eh_georgetown": (-105.6975, 39.7061), "eh_silverplume": (-105.7258, 39.6958), "eh_idaho": (-105.5144, 39.7425),
    "eh_dillon": (-106.0434, 39.6303), "eh_keystone": (-105.9437, 39.6050), "eh_kc": (-94.5786, 39.0997),
    "eh_cove": (-112.5850, 38.5994), "eh_glenwood": (-107.3248, 39.5505), "eh_grandjct": (-108.5506, 39.0639),
    "eh_vail": (-106.3742, 39.6403), "eh_goldenco": (-105.2211, 39.7555), "eh_topeka": (-95.6890, 39.0473),
    "eh_salina": (-97.6114, 38.8403), "eh_limon": (-103.6922, 39.2639), "eh_straight": (-105.9600, 39.6640),
    # Beartooth Highway (US 212, Montana - Wyoming)
    "bt_redlodge": (-109.2468, 45.1858), "bt_pass": (-109.4715, 44.9690), "bt_vista": (-109.4080, 45.0545),
    "bt_store": (-109.5660, 44.9440), "bt_island": (-109.5400, 44.9420), "bt_cooke": (-109.9334, 45.0194),
    "bt_nee": (-110.0014, 45.0034), "bt_froze": (-109.7480, 45.1800), "bt_sturgis": (-103.5091, 44.4097),
    "bt_billings": (-108.5007, 45.7833), "bt_yell": (-110.5500, 44.6200), "bt_helena": (-112.0391, 46.5891),
    "bt_missoula": (-113.9940, 46.8721), "bt_cody": (-109.0565, 44.5263), "bt_bearcreek": (-109.1560, 45.1613),
    "bt_chief": (-109.3900, 44.7600),
    "h7_brentwood": (-121.6958, 37.9319), "h7_saratoga": (-122.0230, 37.2638), "h7_felton": (-122.0733, 37.0513),
    "h7_oakland": (-122.2711, 37.8044), "h7_paloalto": (-122.1430, 37.4419), "h7_alma": (-121.9853, 37.1880),
    # Road to Nowhere (Swain County, NC)
    "bryson": (-83.4474, 35.4282), "fontana_dam": (-83.8048, 35.4517), "proctor": (-83.7170, 35.4670),
    "tunnel": (-83.5405, 35.4597), "noland": (-83.5265, 35.4572), "lv_start": (-83.4775, 35.4491),
    "lv_end": (-83.5379, 35.4589), "lv_west": (-83.8100, 35.4570), "alcoa": (-83.9740, 35.7890),
    "oak_ridge": (-84.2700, 36.0100), "asheville": (-82.5515, 35.5951), "raleigh": (-78.6382, 35.7796),
    "charlotte": (-80.8431, 35.2271), "nashville": (-86.7816, 36.1627), "maryville": (-83.9705, 35.7565),
    "cherokee": (-83.3149, 35.4743), "gatlinburg": (-83.5102, 35.7143), "hazel_mouth": (-83.7230, 35.4610),
    # Richmond, Church Hill (USGS street intersections)
    "rich": (-77.4360, 37.5407), "west_portal": (-77.42450, 37.53580), "east_portal": (-77.41430, 37.52750),
    "st_john": (-77.41925, 37.53175), "jefferson_park": (-77.42080, 37.53480), "libby_hill": (-77.41780, 37.52660),
    "grace_hosp": (-77.4440, 37.5455), "docks": (-77.4170, 37.5228), "collapse": (-77.42380, 37.53550),
    "cliftonforge": (-79.8270, 37.8162), "charleston_wv": (-81.6326, 38.3498), "newport_news": (-76.4730, 36.9790),
    "huntington": (-82.4452, 38.4192), "white_sulphur": (-80.2973, 37.7965),
    # Kiowa Creek (Bennett, Colorado) and the Kansas Pacific line
    "kc_cross": (-104.4084, 39.7525), "bennett": (-104.4277, 39.7589), "strasburg": (-104.3230, 39.7383),
    "comanche": (-104.3190, 39.7400), "kansas_city": (-94.5786, 39.0997), "lawrence": (-95.2353, 38.9717),
    "topeka": (-95.6890, 39.0558), "manhattan_ks": (-96.5717, 39.1836), "junction_city": (-96.8314, 39.0286),
    "abilene": (-97.2142, 38.9172), "salina": (-97.6114, 38.8403), "ellsworth": (-98.2281, 38.7306),
    "hays": (-99.3268, 38.8792), "ellis": (-99.5607, 38.9381), "wakeeney": (-99.8793, 39.0250),
    "oakley": (-100.8638, 39.1333), "sharon_springs": (-101.7516, 38.8978), "cheyenne_wells": (-102.3530, 38.8211),
    "kit_carson": (-102.7924, 38.7633), "hugo": (-103.4697, 39.1361), "limon": (-103.6922, 39.2639),
    "agate": (-103.9433, 39.4619), "deer_trail": (-104.0433, 39.6155), "byers": (-104.2280, 39.7114),
    "black_forest": (-104.7008, 39.0130), "kiowa_town": (-104.4644, 39.3472), "elizabeth": (-104.5967, 39.3600),
    "philadelphia_pa": (-75.1652, 39.9526), "brighton": (-104.8205, 39.9853), "fort_morgan": (-103.7999, 40.2503),
    "platte_mouth": (-104.1350, 40.2700), "colorado_springs": (-104.8214, 38.8339), "aurora": (-104.8319, 39.7294),
    "watkins": (-104.6033, 39.7522),
    # Kinzua Bridge (McKean County, Pennsylvania)
    "kinzua": (-78.5886, 41.7594), "mt_jewett": (-78.6428, 41.7259), "kane": (-78.8114, 41.6626),
    "bradford": (-78.6447, 41.9559), "buffalo": (-78.8784, 42.8864), "pittsburgh_pa": (-79.9959, 40.4406),
    "phoenixville": (-75.5149, 40.1304), "elmira": (-76.8077, 42.0898), "indiana_pa": (-79.1525, 40.6215),
    "harrisburg": (-76.8867, 40.2732), "potter": (-77.95, 41.75), "st_marys": (-78.5611, 41.4278),
    "paris": (2.3522, 48.8566), "garabit": (3.1747, 44.9733), "salt_lake_city": (-111.891, 40.761),
    "brooklyn_br": (-73.9969, 40.7061), "kc_hannibal": (-94.5900, 39.1110), "ridgway": (-78.7289, 41.4203),
    # Natchez Trace
    "natchez": (-91.4032, 31.5604), "nashville_tn": (-86.7816, 36.1627), "tupelo": (-88.7034, 34.2576),
    "jackson_ms": (-90.1848, 32.2988), "franklin_tn": (-86.8689, 35.9251), "double_arch": (-87.0606, 35.8491),
    "emerald_mound": (-91.2465, 31.6352), "mount_locust": (-91.1958, 31.6824), "sunken_trace": (-90.9521, 31.9640),
    "pharr_mounds": (-88.4700, 34.5600), "lewis_grave": (-87.4597, 35.5254), "port_gibson": (-90.9837, 31.9604),
    "cincinnati_oh": (-84.5120, 39.1031), "louisville_ky": (-85.7585, 38.2527), "cairo_il": (-89.1765, 37.0053),
    "memphis": (-90.0490, 35.1495), "vicksburg": (-90.8779, 32.3526), "florence_al": (-87.6773, 34.7998),
    "columbus_ms": (-88.4273, 33.4957), "madisonville_la": (-90.1601, 30.4041), "kosciusko": (-89.5876, 33.0579),
    "lexington_ky": (-84.5037, 38.0406), "pittsburgh_nt": (-79.9959, 40.4406),
    # Rollins Pass (GNIS; tunnel portals from the USGS railroad line)
    "rp_denver": (-104.9903, 39.7392), "rp_union": (-104.9996, 39.7543), "rp_corona": (-105.6853, 39.9344),
    "rp_pass": (-105.6828, 39.9342), "rp_ydl": (-105.6539, 39.9377), "rp_needle": (-105.6624, 39.9413),
    "rp_rifle": (-105.7081, 39.8992), "rp_eportal": (-105.6444, 39.9022), "rp_wportal": (-105.7611, 39.8881),
    "rp_winterpark": (-105.7631, 39.8917), "rp_fraser": (-105.8172, 39.9450), "rp_tolland": (-105.5892, 39.9050),
    "rp_rollinsville": (-105.5011, 39.9172), "rp_arrow": (-105.7617, 39.9172), "rp_james": (-105.6903, 39.8520),
    "rp_craig": (-107.5553, 40.5169), "rp_slc": (-111.8910, 40.7608), "rp_cheyenne": (-104.8202, 41.1400),
    "rp_pueblo": (-104.6139, 38.2556), "rp_dotsero": (-107.0656, 39.6447), "rp_bond": (-106.6956, 39.8725),
    "rp_granby": (-105.9194, 40.0647), "rp_kremmling": (-106.3728, 40.0550), "rp_steamboat": (-106.8164, 40.4728),
    "rp_glenwood": (-107.3248, 39.5505), "rp_gj": (-108.5506, 39.0639), "rp_tennessee": (-106.3111, 39.3625),
    "rp_laramie": (-105.5911, 41.3114), "rp_ogden": (-111.9738, 41.2230), "rp_gross": (-105.3640, 39.9500),
    "rp_boulder": (-105.2705, 40.0150), "rp_pinecliffe": (-105.4336, 39.9297), "rp_sf": (-122.2711, 37.8044),
    "rp_chicago": (-87.6298, 41.8781), "rp_washington": (-77.0365, 38.8977), "rp_nyc": (-74.0060, 40.7128),
    "rp_cheyenne_up": (-104.8202, 41.1400), "rp_omaha": (-95.9345, 41.2565), "rp_reno": (-119.8138, 39.5296),
    # Ridge Route (GNIS)
    "pm_promontory": (-112.5483, 41.6185), "pm_ogden": (-111.9740, 41.2230), "pm_lucin": (-113.9105, 41.3483),
    "pm_terrace": (-113.5330, 41.5020), "pm_kelton": (-113.1064, 41.7460), "pm_rozel": (-112.6467, 41.5860),
    "pm_monument": (-112.8433, 41.7060), "pm_corinne": (-112.1102, 41.5510), "pm_brigham": (-112.0155, 41.5102),
    "pm_bear_river_city": (-112.1275, 41.6166), "pm_slc": (-111.8910, 40.7608), "pm_clearfield": (-112.0261, 41.1108),
    "pm_lakeside": (-112.8655, 41.2224), "pm_midlake": (-112.6647, 41.2238), "pm_prom_point": (-112.4294, 41.2049),
    "pm_hawthorne": (-118.6246, 38.5246), "pm_boise": (-116.2023, 43.6150), "pm_walla": (-118.3430, 46.0646),
    "pm_sacramento": (-121.4944, 38.5816), "pm_omaha": (-95.9345, 41.2565), "pm_sf": (-122.4194, 37.7749),
    "pm_stanford": (-122.1697, 37.4275), "pm_dc": (-77.0369, 38.9072), "pm_nyc": (-74.0060, 40.7128),
    "pm_donner": (-120.3300, 39.3160), "pm_reno": (-119.8138, 39.5296), "pm_cheyenne": (-104.8202, 41.1400),
    "pm_victory": (-112.6900, 41.6200), "pm_chicago": (-87.6298, 41.8781), "pm_washington_st": (-120.5, 47.4),
    "sg_saluda": (-82.3493, 35.2362), "sg_melrose": (-82.3226, 35.2196), "sg_tryon": (-82.2385, 35.2082),
    "sg_asheville": (-82.5540, 35.5951), "sg_spartanburg": (-81.9321, 34.9496), "sg_hendersonville": (-82.4610, 35.3187),
    "sg_landrum": (-82.1893, 35.1751), "sg_inman": (-82.0901, 35.0471), "sg_zirconia": (-82.4162, 35.2418),
    "sg_columbus": (-82.1971, 35.2532), "sg_flat_rock": (-82.4415, 35.2712), "sg_charleston": (-79.9311, 32.7765),
    "sg_columbia": (-81.0348, 34.0007), "sg_cincinnati": (-84.5120, 39.1031), "sg_raleigh": (-78.6382, 35.7796),
    "sg_greenville": (-82.3940, 34.8526), "sg_knoxville": (-83.9207, 35.9606), "sg_atlanta": (-84.3880, 33.7490),
    "sg_lynn": (-82.2346, 35.2285),
    "cr_portland": (-122.6765, 45.5231), "cr_troutdale": (-122.3873, 45.5393), "cr_crown": (-122.2443, 45.5394),
    "cr_latourell": (-122.2181, 45.5369), "cr_shepperd": (-122.1970, 45.5487), "cr_bridalveil": (-122.1803, 45.5543),
    "cr_multnomah": (-122.1154, 45.5761), "cr_oneonta": (-122.0757, 45.5899), "cr_horsetail": (-122.0687, 45.5894),
    "cr_bonneville": (-121.9520, 45.6360), "cr_cascade": (-121.8906, 45.6698), "cr_wyeth": (-121.7650, 45.6930),
    "cr_viento": (-121.6680, 45.6990), "cr_mitchell": (-121.6168, 45.7010), "cr_hoodriver": (-121.5215, 45.7054),
    "cr_twin": (-121.42357, 45.68563), "cr_mosier": (-121.3973, 45.6835), "cr_rowena": (-121.2995, 45.6826),
    "cr_dalles": (-121.1787, 45.5946), "cr_maryhill": (-120.8300, 45.6780), "cr_stonehenge": (-120.8054, 45.6943),
    "cr_mthood": (-121.6958, 45.3734), "cr_seattle": (-122.3321, 47.6062), "cr_salem": (-123.0351, 44.9429),
    "cr_lucerne": (8.3093, 47.0502), "cr_brunnen": (8.6050, 46.9950), "cr_flueelen": (8.6240, 46.9030),
    "pa_durham": (-78.9064, 35.9967),
    "ls_lake": (-122.0700, 48.0080),
    "fp_knoxville": (-83.9207, 35.9606), "fp_gatlinburg": (-83.5102, 35.7143), "fp_pigeonforge": (-83.5549, 35.7884), "fp_wears": (-83.6440, 35.7280),
    "fp_walland": (-83.8210, 35.7300), "fp_cosby": (-83.2310, 35.7880), "fp_chilhowee": (-84.0090, 35.5570), "fp_lookrock": (-83.9410, 35.6340),
    "fp_asheville": (-82.5515, 35.5951), "fp_grandfather": (-81.8120, 36.0990), "fp_newfound": (-83.4253, 35.6111), "fp_nashville": (-86.7816, 36.1627),
    "fp_washington": (-77.0369, 38.9072),
    "ht_boston": (-71.0589, 42.3601), "ht_newyork": (-74.0060, 40.7128), "ht_troy": (-73.6918, 42.7284), "ht_northadams": (-73.1087, 42.7009),
    "ht_florida": (-72.9887, 42.6884), "ht_fitchburg": (-71.8023, 42.5834), "ht_greenfield": (-72.5995, 42.5876), "ht_shelburne": (-72.7390, 42.6040),
    "ht_springfield": (-72.5898, 42.1015), "ht_albany": (-73.7562, 42.6526), "ht_wportal": (-73.0912, 42.6755), "ht_eportal": (-73.0010, 42.6753),
    "ht_shaft": (-73.0465, 42.6755),
    "zw_bridge": (-83.9128, 43.4824), "zw_saginaw": (-83.9508, 43.4195), "zw_baycity": (-83.8889, 43.5945), "zw_zilwaukee": (-83.9205, 43.4761),
    "zw_detroit": (-83.0458, 42.3314), "zw_mackinac": (-84.7277, 45.8174), "zw_sault": (-84.3453, 46.4953), "zw_grayling": (-84.7148, 44.6614),
    "zw_flint": (-83.6875, 43.0125), "zw_miami": (-80.1918, 25.7617), "zw_laredo": (-99.5075, 27.5306), "zw_sanantonio": (-98.4936, 29.4241),
    "zw_mcallen": (-98.2300, 26.2034), "zw_dallas": (-96.7970, 32.7767), "zw_stlouis": (-90.1994, 38.6270), "zw_chicago": (-87.6298, 41.8781),
    "zw_atlanta": (-84.3880, 33.7490), "zw_cincinnati": (-84.5120, 39.1031), "zw_lansing": (-84.5555, 42.7325), "zw_tampa": (-82.4572, 27.9506),
    "zw_washington": (-77.0369, 38.9072), "zw_indianapolis": (-86.1581, 39.7684), "ls_everett": (-122.2021, 47.9790), "ls_seattle": (-122.3321, 47.6062),
    "ls_whidbey": (-122.6550, 48.3500), "ls_oakharbor": (-122.6430, 48.2930), "ls_snohomish": (-122.0982, 47.9129),
    "ls_monroe": (-121.9707, 47.8554), "ls_marysville": (-122.1771, 48.0518), "ls_tacoma": (-122.4443, 47.2529), "pa_raleigh": (-78.6382, 35.7796), "pa_charlotte": (-80.8431, 35.2271),
    "pa_greensboro": (-79.7920, 36.0726), "pa_houston": (-95.3698, 29.7604), "cr_zurich": (8.5417, 47.3769), "cr_bern": (7.4474, 46.9480),
    "rr_la": (-118.2437, 34.0522), "rr_bakersfield": (-119.0187, 35.3733), "rr_castaic": (-118.6229, 34.4889),
    "rr_gorman": (-118.8526, 34.7961), "rr_lebec": (-118.8648, 34.8416), "rr_tejon": (-118.8754, 34.8014),
    "rr_fort_tejon": (-118.8943, 34.8736), "rr_grapevine": (-118.9235, 34.9380), "rr_sandberg": (-118.7095, 34.7411),
    "rr_reservoir_summit": (-118.7292, 34.6622), "rr_liebre": (-118.6540, 34.7121), "rr_pyramid_lake": (-118.7760, 34.6575),
    "rr_pyramid_rock": (-118.7644, 34.6411), "rr_quail_lake": (-118.7380, 34.7700), "rr_sf_valley": (-118.45, 34.20),
    "rr_fresno": (-119.7871, 36.7378), "rr_sacramento": (-121.4944, 38.5816), "rr_sf": (-122.4194, 37.7749),
    "wb_tunnel_n": (-80.00936, 40.43455), "wb_tunnel_s": (-80.01733, 40.42655), "wb_terminal": (-80.0050, 40.4412),
    "wb_pier_s": (-80.00810, 40.43648), "wb_pier_n": (-80.00694, 40.43824), "wb_fortpitt_n": (-80.0138, 40.43763), "wb_fortpitt_s": (-80.02451, 40.43196),
    "wb_liberty_n": (-79.99952, 40.42898), "wb_liberty_s": (-80.00937, 40.41468), "wb_mtwash_n": (-80.0043, 40.43191), "wb_mtwash_s": (-80.00634, 40.42212),
    "wb_pgh": (-79.9959, 40.4406), "wb_stlouis": (-90.1994, 38.6270), "wb_toledo": (-83.5552, 41.6528), "wb_wheeling": (-80.7209, 40.0640),
    "wb_baltimore": (-76.6122, 39.2904), "wb_newyork": (-74.0060, 40.7128), "wb_chicago": (-87.6298, 41.8781), "wb_philadelphia": (-75.1652, 39.9526),
    "wb_dravosburg": (-79.8925, 40.3530), "wb_squirrel": (-79.9300, 40.4300), "wb_westmifflin": (-79.8664, 40.3634), "wb_carson": (-80.0040, 40.4330),
    "wb_denver": (-104.9903, 39.7392), "wb_sf": (-122.4194, 37.7749),
    "rr_santa_clarita": (-118.5426, 34.3917), "rr_piru_gorge": (-118.7564, 34.6352), "rr_peace_valley": (-118.7958, 34.7019),
}


def deg2px(lon, lat, z):
    n = 256 * 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y


class BaseMap:
    def __init__(self, name, z, bbox, exaggerate=1.0, elo=0.0, ehi=900.0, lat_c=41.0, tz=None):
        self.name, self.z, self.tz = name, z, tz or z
        self.elo, self.ehi, self.lat_c = elo, ehi, lat_c
        lon0, lat0, lon1, lat1 = bbox
        x0, y0 = deg2px(lon0, lat1, z)
        x1, y1 = deg2px(lon1, lat0, z)
        self.tx0, self.ty0 = int(x0 // 256), int(y0 // 256)
        self.tx1, self.ty1 = int(x1 // 256), int(y1 // 256)
        self.ox, self.oy = self.tx0 * 256, self.ty0 * 256
        self.exaggerate = exaggerate
        cache = os.path.join(MAPDIR, f"base_{name}.png")
        if os.path.exists(cache):
            self.img = np.asarray(Image.open(cache).convert("RGB")).copy()
        else:
            self.img = self.build()
            Image.fromarray(self.img).save(cache)

    def px(self, lon, lat):
        if self.name == "dp_pacific" and lon < 0:
            lon += 360.0
        x, y = deg2px(lon, lat, self.z)
        return x - self.ox, y - self.oy

    def build(self):
        if self.name in ("vc_air", "vc_close", "eh_air"):
            return self._naip()
        nx, ny = self.tx1 - self.tx0 + 1, self.ty1 - self.ty0 + 1
        f = 2 ** (self.z - self.tz)  # terrain read at a coarser zoom and upsampled (flat cities)
        tx0, ty0 = self.tx0 // f, self.ty0 // f
        mx, my = self.tx1 // f - tx0 + 1, self.ty1 // f - ty0 + 1
        elev = np.zeros((my * 256, mx * 256), np.float32)
        for i in range(mx):
            for j in range(my):
                p = os.path.join(MAPDIR, "tiles", f"{self.tz}_{tx0 + i}_{ty0 + j}.png")
                if not os.path.exists(p):
                    continue
                a = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
                elev[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
        if f > 1:
            elev = cv2.resize(elev, (mx * 256 * f, my * 256 * f), interpolation=cv2.INTER_CUBIC)
            ox, oy = (self.tx0 - tx0 * f) * 256, (self.ty0 - ty0 * f) * 256
            elev = np.ascontiguousarray(elev[oy:oy + ny * 256, ox:ox + nx * 256])
        water = elev <= 0.5
        if self.name.startswith("h8_") and self.z >= 10:  # coastal marsh: smooth the speckle of the sea-level threshold
            water = cv2.medianBlur(water.astype(np.uint8) * 255, 5) > 127
        if self.name in ("aa_nyc", "aa_loc"):  # NYC shoreline from the city's borough polygons
            land = np.zeros(elev.shape, np.uint8)
            for pts in self._boroughs():
                cv2.fillPoly(land, [np.round(pts * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
            if self.name == "aa_nyc":  # inside the city limits (water included) the shoreline polygons decide
                city = np.zeros(elev.shape, np.uint8)
                for pts in self._boroughs("boroughs_water.geojson"):
                    cv2.fillPoly(city, [np.round(pts * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
                water = np.where(city > 0, land == 0, water)
            else:
                water = land == 0
            if self.name == "aa_loc":
                elev[:] = 12.0
        if self.name == "dp_loc":  # Donner Lake: flat water surface at ~1,806 m, flood-filled from its centre
            cx, cy = self.px(-120.2668, 39.3236)
            mask = np.zeros((elev.shape[0] + 2, elev.shape[1] + 2), np.uint8)
            e32 = cv2.GaussianBlur(elev, (0, 0), 0.6).astype(np.float32)
            cv2.floodFill(e32.copy(), mask, (int(cx), int(cy)), 0, 1.2, 1.2, cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
            water |= mask[1:-1, 1:-1] > 0
        if self.name == "cr_ch":  # Lake Lucerne: the terrain tiles carry its bathymetry, so the lake is the low ground (< 435 m) around it
            low = (cv2.GaussianBlur(elev, (0, 0), 0.6) < 435.5).astype(np.uint8)
            xa, ya = self.px(8.22, 47.11)
            xb, yb = self.px(8.68, 46.88)
            box = np.zeros_like(low)
            box[int(ya):int(yb), int(xa):int(xb)] = 1
            n, lab = cv2.connectedComponents(low * box)
            for lon, lat in ((8.43, 47.005), (8.60, 46.95), (8.52, 46.99), (8.61, 46.92)):
                cx, cy = self.px(lon, lat)
                v = lab[int(cy), int(cx)]
                if v > 0:
                    water |= lab == v
        if self.name in ("zw_sag", "wb_pgh"):
            riv = np.zeros(elev.shape, np.uint8)
            with open(os.path.join(MAPDIR, self.name[:2], "nhd_area.geojson")) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                    cv2.fillPoly(riv, [np.round(self._poly_px([q[:2] for q in p[0]]) * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
            water = (riv > 0) | water
        if self.name == "rc_loc":
            riv = np.zeros(elev.shape, np.uint8)
            with open(os.path.join(MAPDIR, "rc", "river_9.geojson")) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                    cv2.fillPoly(riv, [np.round(self._poly_px([q[:2] for q in p[0]]) * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
                    for hole in p[1:]:
                        cv2.fillPoly(riv, [np.round(self._poly_px([q[:2] for q in hole]) * 4).astype(np.int32)], 0, cv2.LINE_AA, shift=2)
            water = riv > 0
        if self.name.startswith("rn_") and self.name != "rn_valley":
            lakes = np.zeros(elev.shape, np.uint8)
            for pts in rn_lake_polys(self):
                cv2.fillPoly(lakes, [np.round(pts * 4).astype(np.int32)], 1, cv2.LINE_AA, shift=2)
            water |= lakes > 0
        if self.name in ("pm_reg", "pm_loc"):  # Great Salt Lake and other lakes from NHD (surface at ~1,280 m, not sea level)
            lk = np.zeros(elev.shape, np.uint8)
            with open(os.path.join(MAPDIR, "pm", "lakes.geojson")) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                pr, g = ft["properties"], ft["geometry"]
                if not g or pr.get("FTYPE") != 390:
                    continue
                for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                    rings = [np.round(self._poly_px([q[:2] for q in r]) * 4).astype(np.int32) for r in p]
                    cv2.fillPoly(lk, rings[:1], 1, cv2.LINE_AA, shift=2)
                    if len(rings) > 1:
                        cv2.fillPoly(lk, rings[1:], 0, cv2.LINE_AA, shift=2)
            water |= lk > 0
        if self.name in ("cr_reg", "cr_gorge", "cr_west", "cr_east"):  # Columbia River pools from NHD areas (not at sea level)
            rv = np.zeros(elev.shape, np.uint8)
            for fn in ("area7.geojson", "area9.geojson"):
                with open(os.path.join(MAPDIR, "cr", fn)) as f:
                    fc = json.load(f)
                for ft in fc["features"]:
                    g = ft["geometry"]
                    if not g:
                        continue
                    for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                        rings = [np.round(self._poly_px([q[:2] for q in r]) * 4).astype(np.int32) for r in p]
                        cv2.fillPoly(rv, rings[:1], 1, cv2.LINE_AA, shift=2)
                        if len(rings) > 1:
                            cv2.fillPoly(rv, rings[1:], 0, cv2.LINE_AA, shift=2)
            water |= rv > 0
        res = 156543.03 * math.cos(math.radians(self.lat_c)) / 2 ** self.z
        e = cv2.GaussianBlur(elev, (0, 0), 0.8) * self.exaggerate
        gy, gx = np.gradient(e, res)
        slope = np.arctan(np.hypot(gx, gy) * 2.2)
        aspect = np.arctan2(-gx, gy)
        az, alt = math.radians(315), math.radians(40)
        shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
        shade = np.clip(shade, 0, 1)
        en = np.clip((elev - self.elo) / (self.ehi - self.elo), 0, 1)
        low = np.array([30, 36, 40], np.float32)
        high = np.array([78, 78, 70], np.float32)
        col = low + (high - low) * en[..., None]
        col = col * (0.45 + 1.45 * shade[..., None])
        if self.name == "aa_loc":
            col[:] = (30, 33, 36)
        col[water] = (14, 22, 32)
        col = np.clip(col, 0, 255).astype(np.uint8)
        self._draw_vectors(col)
        return col

    def _naip(self):
        """USDA NAIP aerial photo (public domain, USGS The National Map), fetched aligned to this tile grid by tools/naip.py."""
        a = np.asarray(Image.open(os.path.join(MAPDIR, "vc", f"naip_{self.name}.jpg")).convert("RGB")).astype(np.float32)
        g = a.mean(axis=2, keepdims=True)
        a = g + (a - g) * 0.78
        a = (a - 128) * 1.06 + 128 - 14
        return np.clip(a, 0, 255).astype(np.uint8)

    def _draw_vc(self, img):
        """Arlington / Handley: TIGER/Line 2023 water, roads and rail (US Census Bureau, public domain)."""
        d = os.path.join(MAPDIR, "vc")
        for fn in ("aw_tarrant.geojson", "aw_dallas.geojson"):
            with open(os.path.join(d, fn)) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                for ring in ft["geometry"]["coordinates"][:1]:
                    pts = self._poly_px(ring)
                    cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], (14, 22, 32), cv2.LINE_AA, shift=2)
        with open(os.path.join(d, "lw_tarrant.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            nm = ft["properties"]["name"]
            big = nm in ("Village Crk", "W Fork Trinity Riv", "West Fork Trinity Riv", "Trinity Riv")
            if not big and self.z < 14:
                continue
            for ln in ft["geometry"]["coordinates"]:
                pts = self._poly_px(ln)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, (52, 84, 112), 3 if big else 1, cv2.LINE_AA, shift=2)
        with open(os.path.join(d, "roads_tarrant.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            mt = ft["properties"]["mtfcc"]
            if mt in ("S1100", "S1200"):
                col, w = (104, 100, 92), 3
            elif mt == "S1400" and self.z >= 15:
                col, w = (70, 70, 68), 1
            else:
                continue
            for ln in ft["geometry"]["coordinates"]:
                pts = self._poly_px(ln)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)
        with open(os.path.join(d, "rails_dfw.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            for ln in ft["geometry"]["coordinates"]:
                pts = self._poly_px(ln)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, (78, 76, 96), 2, cv2.LINE_AA, shift=2)

    def _draw_eh(self, img, sub="eh"):
        """Loveland Pass / Eisenhower Tunnel: TIGER/Line roads (US Census Bureau, public domain)."""
        d = os.path.join(MAPDIR, sub)
        for fn, col, w in (("secondary.geojson", (100, 96, 88), 3), ("primary.geojson", (112, 108, 98), 3)):
            with open(os.path.join(d, fn)) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px(ln)
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _poly_px(self, coords):
        return np.array([self.px(lon, lat) for lon, lat in coords], np.float32)

    def _boroughs(self, src="boroughs.geojson"):
        with open(os.path.join(MAPDIR, "nyc", src)) as f:
            fc = json.load(f)
        out = []
        for ft in fc["features"]:
            for poly in ft["geometry"]["coordinates"]:
                out.append(self._poly_px(poly[0]))
        return out

    def _draw_streets(self, img):
        src = "streets.geojson" if self.name == "aa_loc" else "streets_big.geojson"
        with open(os.path.join(MAPDIR, "nyc", src)) as f:
            fc = json.load(f)
        res = 156543.03 * math.cos(math.radians(self.lat_c)) / 2 ** self.z
        layer = img.copy()
        for ft in fc["features"]:
            g, pr = ft["geometry"], ft["properties"]
            if not g or pr.get("rw_type") not in ("1", "2", "3", "4", "9", "10", "13"):
                continue
            if self.name == "aa_loc":
                w = max(2, int(float(pr.get("streetwidth") or 30) * 0.3048 / res))
                col = (74, 75, 76)
            else:
                w = 2 if pr.get("rw_type") in ("2", "3", "4") else 1
                col = (66, 68, 68) if w == 2 else (54, 57, 58)
            for ln in g["coordinates"]:
                pts = self._poly_px(ln)
                cv2.polylines(layer, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)
        img[:] = layer

    def _draw_rn_local(self, img):
        """Swain County detail: NHD rivers and creeks, USGS roads (all public domain)."""
        rd = os.path.join(MAPDIR, "rn")
        with open(os.path.join(rd, "rivers.geojson")) as f:
            rivers = json.load(f)
        for ft in rivers["features"]:
            g = ft["geometry"]
            big = ft["properties"]["GNIS_NAME"] in ("Little Tennessee River", "Tuckasegee River")
            if self.name != "rn_valley" and big:
                pass
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px(ln)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, (52, 84, 112),
                              (5 if big else 2) if self.name == "rn_valley" else 2, cv2.LINE_AA, shift=2)
        if self.name != "rn_valley":
            for pts in rn_lake_polys(self):
                cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], (14, 22, 32), cv2.LINE_AA, shift=2)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], True, (40, 62, 82), 2, cv2.LINE_AA, shift=2)
        for L, col, w in ((31, (92, 92, 88), 2), (30, (104, 100, 92), 3), (29, (104, 100, 92), 3)):
            with open(os.path.join(rd, f"r_{L}.geojson")) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px(ln)
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_rc_local(self, img):
        """Church Hill streets (USGS The National Map, public domain) and the James River."""
        rd = os.path.join(MAPDIR, "rc")
        for L, col, w in ((32, (64, 66, 68), 2), (31, (84, 84, 82), 3), (30, (96, 94, 88), 4), (29, (104, 100, 92), 5)):
            with open(os.path.join(rd, f"r_{L}.geojson")) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                if not g:
                    continue
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in ln])
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)
        with open(os.path.join(rd, "r_38.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g:
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, (70, 70, 84), 2, cv2.LINE_AA, shift=2)

    def _draw_kc_local(self, img):
        """Kiowa Creek at Bennett: NHD creeks, USGS roads and railroad (public domain)."""
        rd = os.path.join(MAPDIR, "kc")
        res = 156543.03 * math.cos(math.radians(self.lat_c)) / 2 ** self.z
        self._kc_creeks(img, 3, 7)
        for L, col, w in ((32, (60, 62, 62), 2), (31, (82, 82, 80), 3), (30, (92, 90, 86), 4), (29, (104, 100, 92), 6)):
            fp = os.path.join(rd, f"r_{L}.geojson")
            if not os.path.exists(fp):
                continue
            with open(fp) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                if not g:
                    continue
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in ln])
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)
        self._kc_rail(img, "r_38.geojson", (104, 100, 128), 4)

    def _draw_kz_local(self, img):
        """Kinzua Creek valley: NHD creeks, USGS roads (public domain)."""
        self._kz_creeks(img, 3, 8)
        for L, col, w in ((32, (70, 72, 72), 3), (30, (100, 98, 92), 5)):
            fp = os.path.join(MAPDIR, "kz", f"r_{L}.geojson")
            with open(fp) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                if not g:
                    continue
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in ln])
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_nt_park(self, img, w=2):
        """Natchez Trace Parkway boundary (NPS Land Resources Division, public domain)."""
        with open(os.path.join(MAPDIR, "nt", "natr.geojson")) as f:
            fc = json.load(f)
        layer = img.copy()
        for ft in fc["features"]:
            g = ft["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in poly[0]])
                cv2.fillPoly(layer, [np.round(pts * 4).astype(np.int32)], (60, 92, 58), cv2.LINE_AA, shift=2)
                cv2.polylines(layer, [np.round(pts * 4).astype(np.int32)], True, (84, 120, 76), w, cv2.LINE_AA, shift=2)
        cv2.addWeighted(layer, 0.8, img, 0.2, 0, img)

    def _rp_lines(self, img, fn, col, w, filt=None):
        fp = os.path.join(MAPDIR, "rp", fn)
        if not os.path.exists(fp):
            return
        with open(fp) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g or (filt and not filt(ft["properties"])):
                continue
            if g["type"] in ("Polygon", "MultiPolygon"):
                for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in poly[0]])
                    cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], col, cv2.LINE_AA, shift=2)
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_rp(self, img):
        """Rollins Pass / Moffat Tunnel area: USGS NHD streams and lakes, The National Map roads, trails and railroads."""
        big = ("Fraser River", "South Boulder Creek", "Clear Creek", "South Platte River", "Boulder Creek")
        if self.name == "rp_loc":
            self._rp_lines(img, "creeks.geojson", (50, 80, 106), 2)
            self._rp_lines(img, "creeks.geojson", (62, 98, 128), 4, lambda p: p.get("gnis_name") in big)
            self._rp_lines(img, "lakes.geojson", (40, 66, 92), 1)
            self._rp_lines(img, "r_37.geojson", (64, 70, 64), 2)
            self._rp_lines(img, "r_32.geojson", (70, 72, 72), 2)
            self._rp_lines(img, "r_30.geojson", (96, 94, 88), 5)
            self._rp_lines(img, "r_38.geojson", (84, 84, 104), 3)
        else:
            self._rp_lines(img, "mid_creeks.geojson", (56, 90, 120), 3)
            self._rp_lines(img, "mid_lakes.geojson", (40, 66, 92), 1)
            self._rp_lines(img, "mid_30.geojson", (78, 78, 74), 2)
            self._rp_lines(img, "mid_29.geojson", (96, 94, 88), 4)
            self._rp_lines(img, "mid_38.geojson", (80, 80, 98), 2)

    def _rr_lines(self, img, fn, col, w, filt=None):
        fp = os.path.join(MAPDIR, "rr", fn)
        if not os.path.exists(fp):
            return
        with open(fp) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g or (filt and not filt(ft["properties"])):
                continue
            if g["type"] in ("Polygon", "MultiPolygon"):
                for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in poly[0]])
                    cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], col, cv2.LINE_AA, shift=2)
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _pm_lines(self, img, fn, col, w, filt=None):
        fp = os.path.join(MAPDIR, "pm", fn)
        if not os.path.exists(fp):
            return
        with open(fp) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g or (filt and not filt(ft["properties"])):
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _sg_lines(self, img, fn, col, w, filt=None):
        fp = os.path.join(MAPDIR, "sg", fn)
        if not os.path.exists(fp):
            return
        with open(fp) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g or (filt and not filt(ft["properties"])):
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_sg(self, img):
        """Blue Ridge escarpment: NHD streams, The National Map roads and railroads."""
        big = lambda p: (p.get("GNIS_NAME") or p.get("gnis_name")) in ("North Pacolet River", "Pacolet River", "Green River", "Broad River", "French Broad River")
        if self.name == "sg_loc":
            self._sg_lines(img, "creeks.geojson", (50, 80, 106), 2)
            self._sg_lines(img, "creeks.geojson", (66, 104, 136), 5, big)
            self._sg_lines(img, "r_31.geojson", (70, 72, 72), 2)
            self._sg_lines(img, "r_30.geojson", (86, 84, 80), 3)
            self._sg_lines(img, "r_29.geojson", (100, 98, 92), 5)
        else:
            self._sg_lines(img, "creeks.geojson", (56, 90, 120), 3, big)
            self._sg_lines(img, "r_29.geojson", (84, 82, 76), 3)
            self._sg_lines(img, "r_38.geojson", (72, 72, 86), 2)

    def _cr_lines(self, img, fn, col, w, filt=None):
        fp = os.path.join(MAPDIR, "cr", fn)
        if not os.path.exists(fp):
            return
        with open(fp) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g or (filt and not filt(ft["properties"])):
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_cr(self, img):
        """Columbia River Gorge: The National Map roads and railroads (river areas are filled in build)."""
        if self.z >= 13:
            self._cr_lines(img, "r_32w.geojson" if self.name == "cr_west" else "r_32e.geojson", (64, 66, 66), 2)
            self._cr_lines(img, "r_31.geojson", (72, 72, 70), 2)
            self._cr_lines(img, "r_30.geojson", (84, 82, 78), 3)
            self._cr_lines(img, "r_38.geojson", (70, 70, 84), 2)
            self._cr_lines(img, "r_29.geojson", (98, 96, 90), 5)
        else:
            self._cr_lines(img, "r_38.geojson", (68, 68, 82), 2)
            self._cr_lines(img, "r_30.geojson", (78, 76, 72), 2)
            self._cr_lines(img, "r_29.geojson", (92, 90, 84), 3)

    def _draw_pm(self, img):
        """Northern Utah: NHD rivers, The National Map roads and railroads (lakes are filled in build)."""
        big = lambda p: (p.get("GNIS_NAME") or p.get("gnis_name")) in ("Bear River", "Weber River", "Malad River", "Jordan River", "Ogden River")
        if self.name == "pm_loc":
            self._pm_lines(img, "creeks.geojson", (46, 70, 90), 2)
            self._pm_lines(img, "r_30.geojson", (84, 82, 76), 3)
            self._pm_lines(img, "r_29.geojson", (96, 94, 88), 4)
        else:
            self._pm_lines(img, "creeks.geojson", (52, 84, 112), 3, big)
            self._pm_lines(img, "r_30.geojson", (66, 66, 62), 2)
            self._pm_lines(img, "r_29.geojson", (86, 84, 78), 3)
            self._pm_lines(img, "r_38.geojson", (70, 70, 84), 2)

    def _draw_rr(self, img):
        """Ridge Route corridor: USGS NHD streams, lakes and aqueduct; The National Map roads."""
        aq = lambda p: "Aqueduct" in (p.get("gnis_name") or "")
        if self.name == "rr_loc":
            self._rr_lines(img, "r_32.geojson", (66, 68, 68), 2)
            self._rr_lines(img, "r_31.geojson", (80, 80, 78), 2)
            self._rr_lines(img, "r_30.geojson", (92, 90, 86), 3)
            self._rr_lines(img, "creeks.geojson", (52, 84, 112), 3, lambda p: not aq(p))
            self._rr_lines(img, "creeks.geojson", (70, 120, 160), 4, aq)
            self._rr_lines(img, "lakes.geojson", (28, 52, 76), 1)
            self._rr_lines(img, "r_29.geojson", (110, 106, 98), 5)
        else:
            self._rr_lines(img, "mid_30.geojson", (78, 78, 74), 2)
            self._rr_lines(img, "creeks.geojson", (52, 84, 112), 2, lambda p: not aq(p))
            self._rr_lines(img, "creeks.geojson", (70, 120, 160), 3, aq)
            self._rr_lines(img, "lakes.geojson", (28, 52, 76), 1)
            self._rr_lines(img, "mid_29.geojson", (100, 98, 92), 3)

    def _kz_creeks(self, img, w_small, w_main):
        with open(os.path.join(MAPDIR, "kz", "creeks.geojson")) as f:
            fc = json.load(f)
        main = ("Kinzua Creek",)
        for ft in sorted(fc["features"], key=lambda ft: ft["properties"].get("GNIS_NAME") in main):
            g = ft["geometry"]
            if not g:
                continue
            nm = ft["properties"].get("GNIS_NAME")
            big = nm in main or nm == "Allegheny River"
            w = w_main if big else w_small
            col = (66, 104, 136) if nm in main else (52, 84, 112)
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _kc_creeks(self, img, w_small, w_kiowa):
        with open(os.path.join(MAPDIR, "kc", "creeks.geojson")) as f:
            fc = json.load(f)
        for ft in sorted(fc["features"], key=lambda ft: ft["properties"].get("GNIS_NAME") == "Kiowa Creek"):
            g = ft["geometry"]
            if not g:
                continue
            nm = ft["properties"].get("GNIS_NAME")
            w = w_kiowa if nm == "Kiowa Creek" else (w_small + 1 if nm == "South Platte River" else w_small)
            col = (66, 104, 136) if nm == "Kiowa Creek" else (52, 84, 112)
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _kc_rail(self, img, src, col, w):
        with open(os.path.join(MAPDIR, "kc", src)) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            g = ft["geometry"]
            if not g:
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_zw(self, img):
        with open(os.path.join(MAPDIR, "ne_10m_lakes.geojson")) as f:
            lakes = json.load(f)
        for ft in lakes["features"]:
            g = ft["geometry"]
            for poly in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
                pts = self._poly_px(poly[0])
                cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], (14, 22, 32), cv2.LINE_AA, shift=2)
        for fn, col, w in (("r_30.geojson", (78, 78, 74), 2), ("r_29.geojson", (100, 98, 92), 4)):
            with open(os.path.join(MAPDIR, "zw", fn)) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                if not g:
                    continue
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in ln])
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_wb(self, img):
        for fn, col, w in (("r_32.geojson", (62, 62, 60), 1), ("r_31.geojson", (78, 78, 74), 2), ("r_33.geojson", (84, 84, 80), 2),
                           ("r_30.geojson", (96, 94, 88), 3), ("r_29.geojson", (112, 110, 102), 4), ("r_38.geojson", (70, 60, 52), 2)):
            with open(os.path.join(MAPDIR, "wb", fn)) as f:
                fc = json.load(f)
            for ft in fc["features"]:
                g = ft["geometry"]
                if not g:
                    continue
                for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                    pts = self._poly_px([p[:2] for p in ln])
                    cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_h8(self, img):
        with open(os.path.join(MAPDIR, "h8", "roads_tiger.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            pr, g = ft["properties"], ft["geometry"]
            if pr["name"] == "Old Hwy 87":
                continue
            col, w = ((104, 100, 92), 3) if pr["mtfcc"] == "S1100" or pr["name"] == "State Hwy 87" else ((80, 80, 76), 2)
            if self.name == "h8_loc" and pr["mtfcc"] not in ("S1100", "S1200"):
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_h7(self, img):
        with open(os.path.join(MAPDIR, "h7", "roads_tiger.geojson")) as f:
            fc = json.load(f)
        for ft in fc["features"]:
            pr, g = ft["properties"], ft["geometry"]
            mt = pr["mtfcc"]
            if mt in ("S1100", "S1200"):
                col, w = (104, 100, 92), 3
            elif mt == "S1400" and self.name == "h7_sum":
                col, w = (78, 78, 74), 2
            else:
                continue
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px([p[:2] for p in ln])
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)

    def _draw_vectors(self, img):
        if self.name in ("bt_reg", "bt_loc", "bt_top"):
            self._draw_eh(img, "bt")
            self.states = {}
            return
        if self.name in ("eh_reg", "eh_loc"):
            self._draw_eh(img)
            self.states = {}
            return
        if self.name == "vc_loc":
            self._draw_vc(img)
            self.states = {}
            return
        if self.name in ("h7_loc", "h7_sum"):
            self._draw_h7(img)
            self.states = {}
            return
        if self.name in ("h8_loc", "h8_sp"):
            self._draw_h8(img)
            self.states = {}
            return
        if self.name == "wb_pgh":
            self._draw_wb(img)
            self.states = {}
            return
        if self.name == "zw_sag":
            self._draw_zw(img)
            self.states = {}
            return
        if self.name in ("aa_nyc", "aa_loc"):
            self._draw_streets(img)
            for pts in self._boroughs():
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], True, (70, 84, 96), 2, cv2.LINE_AA, shift=2)
            self.states = {}
            return
        if self.name == "dp_pacific":
            self.states = {}
            return
        if self.name in ("rn_lake", "rn_valley", "rn_loc"):
            self._draw_rn_local(img)
            self.states = {}
            return
        if self.name == "rc_loc":
            self._draw_rc_local(img)
            self.states = {}
            return
        if self.name == "kc_loc":
            self._draw_kc_local(img)
            self.states = {}
            return
        if self.name == "kz_loc":
            self._draw_kz_local(img)
            self.states = {}
            return
        if self.name == "nt_loc":
            self._draw_nt_park(img, 3)
            self.states = {}
            return
        if self.name in ("rp_mid", "rp_loc"):
            self._draw_rp(img)
            self.states = {}
            return
        if self.name in ("rr_mid", "rr_loc"):
            self._draw_rr(img)
            self.states = {}
            return
        if self.name in ("pm_reg", "pm_loc"):
            self._draw_pm(img)
            self.states = {}
            return
        if self.name in ("sg_mid", "sg_loc"):
            self._draw_sg(img)
            self.states = {}
            return
        if self.name in ("cr_gorge", "cr_west", "cr_east"):
            self._draw_cr(img)
            self.states = {}
            return
        if self.z >= 13:
            self.states = {}
            return
        with open(os.path.join(MAPDIR, "ne_10m_rivers_lake_centerlines.geojson")) as f:
            rivers = json.load(f)
        for ft in rivers["features"]:
            g = ft["geometry"]
            lines = g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]
            for ln in lines:
                pts = self._poly_px(ln)
                if not len(pts):
                    continue
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, (52, 84, 112), 2, cv2.LINE_AA, shift=2)
        with open(os.path.join(MAPDIR, "ne_10m_lakes.geojson")) as f:
            lakes = json.load(f)
        for ft in lakes["features"]:
            g = ft["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                pts = self._poly_px(poly[0])
                cv2.fillPoly(img, [np.round(pts * 4).astype(np.int32)], (14, 22, 32), cv2.LINE_AA, shift=2)
        if self.name.startswith("aa_"):
            roads_file = None
        else:
            roads_file = ("roads_cg.geojson" if self.name.startswith("cg_") else
                          "roads_dp.geojson" if self.name.startswith("dp_") else
                          "roads_rn.geojson" if self.name.startswith("rn_") else "roads_rc.geojson" if self.name.startswith("rc_") else
                          "roads_kc.geojson" if self.name.startswith("kc_") else "roads_kz.geojson" if self.name.startswith("kz_") else
                          "roads_nt.geojson" if self.name.startswith("nt_") else
                          "roads_rp.geojson" if self.name.startswith("rp_") else
                          "roads_rr.geojson" if self.name.startswith("rr_") else "roads_pm.geojson" if self.name.startswith("pm_") else "roads_sg.geojson" if self.name.startswith("sg_") else "roads_cr.geojson" if self.name.startswith("cr_") else "roads_pa.geojson" if self.name.startswith("pa_") else "roads_ls.geojson" if self.name.startswith("ls_") else "roads_fp.geojson" if self.name.startswith("fp_") else "roads_ht.geojson" if self.name.startswith("ht_") else "roads_zw.geojson" if self.name.startswith("zw_") else "roads_wb.geojson" if self.name.startswith("wb_") else "roads_h8.geojson" if self.name.startswith("h8_") else "roads_h7.geojson" if self.name.startswith("h7_") else "roads_vc.geojson" if self.name.startswith("vc_") else "roads_eh.geojson" if self.name.startswith("eh_") else "roads_bt.geojson" if self.name.startswith("bt_") else "roads_i80.geojson")
        roads = {"features": []}
        if roads_file:
            with open(os.path.join(MAPDIR, roads_file)) as f:
                roads = json.load(f)
        for ft in roads["features"]:
            g = ft["geometry"]
            if self.name == "dp_pacific":
                continue
            if self.name[:3] in ("cg_", "dp_", "rn_", "rc_", "kc_", "kz_", "nt_", "rp_", "rr_", "pm_", "sg_", "cr_", "pa_", "ls_", "fp_", "ht_", "zw_", "wb_", "h8_", "h7_", "vc_", "eh_", "bt_"):
                if (self.z <= 6 or (self.z <= 7 and self.name.startswith("rn_")) or (self.z <= 8 and self.name[:3] in ("kc_", "kz_", "nt_", "rp_", "rr_", "pm_", "sg_", "cr_", "pa_", "ls_", "fp_", "ht_", "zw_", "wb_", "h8_", "h7_", "vc_", "eh_", "bt_"))) and ft["properties"]["level"] != "Interstate":
                    continue
                col, w = ((86, 86, 82), 2) if ft["properties"]["level"] == "Interstate" else ((96, 92, 84), 2)
            else:
                col, w = ((120, 116, 104), 3) if ft["properties"]["name"] == "80" else ((92, 92, 88), 2)
            for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
                pts = self._poly_px(ln)
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], False, col, w, cv2.LINE_AA, shift=2)
        if self.name == "kc_mid":
            self._kc_creeks(img, 2, 4)
            self._kc_rail(img, "mid_38.geojson", (74, 74, 90), 2)
        if self.name == "kz_mid":
            self._kz_creeks(img, 2, 5)
        with open(os.path.join(MAPDIR, "ne_10m_admin_1_states_provinces_lakes.geojson")) as f:
            states = json.load(f)
        self.states = {}
        for ft in states["features"]:
            pr = ft["properties"]
            if pr.get("adm0_a3") not in ("USA", "CAN"):
                continue
            g = ft["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            arrs = [self._poly_px(p[0]) for p in polys]
            self.states[pr.get("name")] = arrs
            for pts in arrs:
                cv2.polylines(img, [np.round(pts * 4).astype(np.int32)], True, (95, 98, 100), 2, cv2.LINE_AA, shift=2)


@functools.lru_cache(maxsize=8)
def basemap(name):
    if name == "aa_ne":
        return BaseMap("aa_ne", 10, (-74.9, 40.3, -70.5, 42.85), 2.2, 0.0, 900.0, 41.5)
    if name == "aa_nyc":
        return BaseMap("aa_nyc", 14, (-74.06, 40.62, -73.86, 40.78), 2.0, 0.0, 70.0, 40.7, tz=12)
    if name == "aa_loc":
        return BaseMap("aa_loc", 17, (-74.007, 40.677, -73.971, 40.699), 1.0, 0.0, 60.0, 40.69, tz=15)
    if name == "rc_reg":
        return BaseMap("rc_reg", 9, (-82.8, 36.5, -75.8, 39.2), 2.2, 0.0, 1400.0, 37.8)
    if name == "rc_loc":
        return BaseMap("rc_loc", 16, (-77.4400, 37.5180, -77.4000, 37.5440), 2.5, 0.0, 70.0, 37.53, tz=14)
    if name == "ht_ma":
        return BaseMap("ht_ma", 8, (-75.6, 40.4, -69.8, 43.3), 1.6, 0.0, 1300.0, 42.0)
    if name == "h8_us":
        return BaseMap("h8_us", 6, (-106.0, 24.0, -82.0, 38.0), 1.2, 0.0, 2400.0, 31.0)
    if name == "h8_reg":
        return BaseMap("h8_reg", 10, (-95.7, 28.85, -93.3, 30.3), 6.0, 0.0, 40.0, 29.6)
    if name == "h8_loc":
        return BaseMap("h8_loc", 12, (-94.5, 29.45, -93.75, 29.85), 4.0, 0.0, 12.0, 29.65, tz=11)
    if name == "h8_sp":
        return BaseMap("h8_sp", 14, (-94.0, 29.69, -93.83, 29.80), 8.0, 0.0, 8.0, 29.74)
    if name == "vc_us":
        return BaseMap("vc_us", 7, (-109.5, 26.0, -86.5, 42.5), 1.6, 0.0, 3600.0, 35.0)
    if name == "vc_reg":
        return BaseMap("vc_reg", 12, (-97.78, 32.52, -96.55, 33.36), 2.4, 120.0, 330.0, 32.95)
    if name == "vc_loc":
        return BaseMap("vc_loc", 14, (-97.27, 32.69, -97.07, 32.785), 3.0, 140.0, 215.0, 32.74)
    if name == "vc_air":
        return BaseMap("vc_air", 16, (-97.235, 32.690, -97.150, 32.760), 1.0, 0.0, 1.0, 32.725)
    if name == "vc_close":
        return BaseMap("vc_close", 18, (-97.1840, 32.7278, -97.1712, 32.7342), 1.0, 0.0, 1.0, 32.731)
    if name == "bt_us":
        return BaseMap("bt_us", 7, (-116.0, 41.0, -100.6, 48.4), 1.4, 0.0, 3400.0, 45.0)
    if name == "bt_reg":
        return BaseMap("bt_reg", 10, (-110.75, 44.56, -108.75, 45.72), 1.2, 900.0, 3700.0, 45.1)
    if name == "bt_loc":
        return BaseMap("bt_loc", 12, (-110.04, 44.865, -109.16, 45.245), 1.0, 1500.0, 3700.0, 45.05)
    if name == "bt_top":
        return BaseMap("bt_top", 13, (-109.61, 44.905, -109.36, 45.115), 0.9, 2000.0, 3700.0, 45.0)
    if name == "eh_us":
        return BaseMap("eh_us", 7, (-115.0, 34.0, -92.0, 44.0), 1.4, 0.0, 3800.0, 39.0)
    if name == "eh_col":
        return BaseMap("eh_col", 10, (-107.2, 39.0, -104.4, 40.3), 1.3, 1500.0, 4300.0, 39.6)
    if name == "eh_reg":
        return BaseMap("eh_reg", 13, (-106.02, 39.58, -105.63, 39.77), 1.0, 2300.0, 5200.0, 39.68)
    if name == "eh_loc":
        return BaseMap("eh_loc", 15, (-105.95, 39.650, -105.86, 39.694), 0.8, 2800.0, 5600.0, 39.67)
    if name == "eh_air":
        return BaseMap("eh_air", 16, (-105.917, 39.652, -105.868, 39.688), 1.0, 0.0, 1.0, 39.67)
    if name == "h7_us":
        return BaseMap("h7_us", 8, (-125.5, 32.0, -113.0, 42.5), 1.2, 0.0, 3200.0, 37.5)
    if name == "h7_reg":
        return BaseMap("h7_reg", 11, (-122.80, 36.72, -121.40, 38.08), 2.0, 0.0, 1300.0, 37.4)
    if name == "h7_loc":
        return BaseMap("h7_loc", 13, (-122.18, 36.93, -121.80, 37.31), 1.6, 0.0, 1150.0, 37.12)
    if name == "h7_sum":
        return BaseMap("h7_sum", 15, (-122.03, 37.075, -121.935, 37.175), 1.4, 0.0, 900.0, 37.125)
    if name == "wb_us":
        return BaseMap("wb_us", 7, (-100.0, 30.0, -70.0, 46.5), 1.2, 0.0, 2400.0, 39.0)
    if name == "wb_pa":
        return BaseMap("wb_pa", 10, (-81.5, 39.8, -78.8, 41.2), 2.0, 180.0, 900.0, 40.5)
    if name == "wb_pgh":
        return BaseMap("wb_pgh", 15, (-80.075, 40.405, -79.955, 40.465), 2.6, 205.0, 400.0, 40.435, tz=13)
    if name == "zw_us":
        return BaseMap("zw_us", 7, (-106.5, 24.0, -74.5, 49.0), 1.0, 0.0, 2400.0, 37.0, tz=6)
    if name == "zw_mi":
        return BaseMap("zw_mi", 9, (-87.8, 41.4, -81.3, 46.8), 3.0, 150.0, 520.0, 44.0)
    if name == "zw_sag":
        return BaseMap("zw_sag", 12, (-84.30, 43.30, -83.50, 43.80), 4.0, 170.0, 220.0, 43.55)
    if name == "ht_hm":
        return BaseMap("ht_hm", 12, (-73.21, 42.60, -72.89, 42.75), 2.0, 150.0, 950.0, 42.675)
    if name == "fp_tn":
        return BaseMap("fp_tn", 8, (-86.0, 34.5, -78.0, 37.8), 1.6, 0.0, 2000.0, 36.0)
    if name == "fp_sm":
        return BaseMap("fp_sm", 11, (-84.25, 35.38, -82.85, 36.05), 1.6, 200.0, 2000.0, 35.7)
    if name == "ls_wa":
        return BaseMap("ls_wa", 10, (-124.1, 46.85, -120.5, 49.0), 1.2, 0.0, 3000.0, 47.9)
    if name == "pa_nc":
        return BaseMap("pa_nc", 8, (-84.4, 33.7, -75.4, 36.7), 1.8, 0.0, 1800.0, 35.4)
    if name == "cr_us":
        return BaseMap("cr_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3600.0, 38.0)
    if name == "cr_reg":
        return BaseMap("cr_reg", 10, (-123.2, 45.1, -120.4, 46.1), 1.8, 0.0, 2400.0, 45.6)
    if name == "cr_gorge":
        return BaseMap("cr_gorge", 11, (-122.45, 45.45, -121.05, 45.80), 1.6, 0.0, 1500.0, 45.62)
    if name == "cr_west":
        return BaseMap("cr_west", 13, (-122.34, 45.49, -122.00, 45.63), 1.4, 0.0, 1000.0, 45.56)
    if name == "cr_east":
        return BaseMap("cr_east", 13, (-121.68, 45.63, -121.26, 45.74), 1.4, 0.0, 900.0, 45.69)
    if name == "cr_ch":
        return BaseMap("cr_ch", 9, (5.8, 45.7, 10.6, 47.9), 1.6, 200.0, 3800.0, 46.8)
    if name == "sg_us":
        return BaseMap("sg_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3600.0, 38.0)
    if name == "sg_reg":
        return BaseMap("sg_reg", 8, (-85.5, 33.5, -79.0, 37.0), 2.0, 0.0, 1800.0, 35.2)
    if name == "sg_mid":
        return BaseMap("sg_mid", 11, (-83.2, 34.75, -81.6, 35.75), 1.6, 150.0, 1500.0, 35.25)
    if name == "sg_loc":
        return BaseMap("sg_loc", 14, (-82.42, 35.17, -82.26, 35.25), 1.4, 300.0, 750.0, 35.21)
    if name == "pm_us":
        return BaseMap("pm_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3600.0, 38.0)
    if name == "pm_west":
        return BaseMap("pm_west", 7, (-124.0, 36.5, -109.5, 47.5), 1.8, 0.0, 3400.0, 42.0)
    if name == "pm_reg":
        return BaseMap("pm_reg", 10, (-114.3, 40.5, -111.6, 42.1), 1.5, 1200.0, 3000.0, 41.3)
    if name == "pm_loc":
        return BaseMap("pm_loc", 13, (-112.80, 41.50, -112.30, 41.72), 1.3, 1280.0, 2100.0, 41.6)
    if name == "rr_us":
        return BaseMap("rr_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3600.0, 38.0)
    if name == "rr_reg":
        return BaseMap("rr_reg", 8, (-121.6, 33.4, -116.4, 36.6), 1.8, 0.0, 2600.0, 35.0)
    if name == "rr_mid":
        return BaseMap("rr_mid", 11, (-119.2, 34.25, -118.3, 35.15), 1.4, 200.0, 2200.0, 34.7)
    if name == "rr_loc":
        return BaseMap("rr_loc", 13, (-118.95, 34.45, -118.55, 34.95), 1.2, 300.0, 2100.0, 34.7)
    if name == "rp_us":
        return BaseMap("rp_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3600.0, 38.0)
    if name == "rp_reg":
        return BaseMap("rp_reg", 8, (-112.8, 36.6, -101.6, 42.8), 1.6, 1100.0, 4300.0, 39.7)
    if name == "rp_mid":
        return BaseMap("rp_mid", 12, (-105.98, 39.62, -104.80, 40.12), 1.3, 1550.0, 4100.0, 39.87)
    if name == "rp_loc":
        return BaseMap("rp_loc", 14, (-105.80, 39.84, -105.58, 39.97), 1.1, 2550.0, 4050.0, 39.9)
    if name == "nt_us":
        return BaseMap("nt_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3200.0, 38.0)
    if name == "nt_reg":
        return BaseMap("nt_reg", 8, (-92.6, 30.6, -85.4, 37.0), 2.2, 0.0, 600.0, 33.8)
    if name == "nt_loc":
        return BaseMap("nt_loc", 11, (-91.5, 31.45, -90.9, 32.0), 2.6, 0.0, 160.0, 31.7)
    if name == "kz_us":
        return BaseMap("kz_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3200.0, 38.0)
    if name == "kz_atl":
        return BaseMap("kz_atl", 4, (-100.0, 30.0, 12.0, 56.0), 6.0, 0.0, 3000.0, 43.0)
    if name == "kz_reg":
        return BaseMap("kz_reg", 8, (-81.5, 39.6, -73.5, 43.2), 1.8, 0.0, 900.0, 41.4)
    if name == "kz_mid":
        return BaseMap("kz_mid", 12, (-79.0, 41.55, -78.35, 41.90), 1.6, 380.0, 720.0, 41.72)
    if name == "kz_loc":
        return BaseMap("kz_loc", 16, (-78.612, 41.748, -78.565, 41.771), 1.2, 400.0, 680.0, 41.76, tz=14)
    if name == "kc_us":
        return BaseMap("kc_us", 6, (-126.0, 24.0, -66.0, 50.0), 2.2, 0.0, 3200.0, 38.0)
    if name == "kc_reg":
        return BaseMap("kc_reg", 8, (-105.6, 36.6, -93.9, 41.4), 1.6, 200.0, 3800.0, 39.0)
    if name == "kc_mid":
        return BaseMap("kc_mid", 11, (-105.3, 38.8, -103.9, 40.4), 2.2, 1450.0, 2700.0, 39.6)
    if name == "kc_loc":
        return BaseMap("kc_loc", 14, (-104.62, 39.68, -104.28, 39.84), 3.5, 1570.0, 1780.0, 39.76)
    if name == "rn_us":
        return BaseMap("rn_us", 7, (-96.0, 27.0, -70.0, 43.0), 3.0, 0.0, 2000.0, 35.0)
    if name == "rn_reg":
        return BaseMap("rn_reg", 10, (-85.6, 34.9, -82.2, 36.4), 1.6, 150.0, 1800.0, 35.6)
    if name in ("rn_lake", "rn_valley"):
        return BaseMap(name, 13, (-83.92, 35.37, -83.38, 35.59), 1.2, 480.0, 1700.0, 35.48)
    if name == "rn_loc":
        return BaseMap("rn_loc", 14, (-83.62, 35.40, -83.42, 35.50), 1.1, 480.0, 1500.0, 35.45)
    if name == "dp_us":
        return BaseMap("dp_us", 6, (-126.0, 31.0, -88.0, 47.0), 3.0, 0.0, 3200.0, 40.0)
    if name == "dp_sierra":
        return BaseMap("dp_sierra", 10, (-121.7, 38.45, -119.6, 39.75), 1.3, 0.0, 3000.0, 39.0)
    if name == "dp_loc":
        return BaseMap("dp_loc", 13, (-120.45, 39.26, -120.15, 39.37), 1.0, 1700.0, 2700.0, 39.3)
    if name == "dp_pacific":
        return BaseMap("dp_pacific", 4, (95.0, 5.0, 255.0, 58.0), 8.0, 0.0, 3000.0, 30.0)
    if name == "cg_east":
        return BaseMap("cg_east", 6, (-106.0, 18.0, -54.0, 50.0), 6.0, 0.0, 1100.0, 36.0)
    if name == "cg_reg":
        return BaseMap("cg_reg", 9, (-87.0, 35.0, -81.0, 39.0), 1.8, 150.0, 1300.0, 37.0)
    if name == "cg_mid":
        return BaseMap("cg_mid", 11, (-84.4, 36.25, -82.9, 37.05), 1.4, 250.0, 1200.0, 36.6)
    if name == "cg_loc":
        return BaseMap("cg_loc", 14, (-83.77, 36.555, -83.59, 36.655), 1.0, 320.0, 900.0, 36.6)
    if name == "us":
        return BaseMap("us", 6, (-126.0, 23.0, -65.0, 51.0), 2.2, 0.0, 3200.0, 38.0)
    if name == "wy":
        return BaseMap("wy", 9, (-111.6, 40.4, -103.6, 45.3), 1.2, 1100.0, 3800.0, 42.8)
    if name == "loc":
        return BaseMap("loc", 11, (-107.7, 40.95, -105.1, 42.25), 1.0, 1850.0, 3400.0, 41.6)
    raise KeyError(name)


def rn_lake_polys(bm):
    """Fontana Lake (and the other TVA lakes in view) from the USGS National Hydrography Dataset, in basemap px."""
    out = []
    with open(os.path.join(MAPDIR, "rn", "wb_all.geojson")) as f:
        fc = json.load(f)
    for ft in fc["features"]:
        g = ft["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for p in polys:
            out.append(bm._poly_px(p[0]))
    return out


@functools.lru_cache(maxsize=2)
def rn_lake_lonlat():
    with open(os.path.join(MAPDIR, "rn", "wb_all.geojson")) as f:
        fc = json.load(f)
    out = []
    for ft in fc["features"]:
        if ft["properties"].get("GNIS_NAME") != "Fontana Lake":
            continue
        g = ft["geometry"]
        for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            out.append(np.array(p[0], np.float64))
    return out


@functools.lru_cache(maxsize=2)
def rn_park_lonlat():
    with open(os.path.join(MAPDIR, "rn", "grsm.geojson")) as f:
        fc = json.load(f)
    out = []
    for ft in fc["features"]:
        g = ft["geometry"]
        for p in (g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]):
            if len(p[0]) > 50:
                out.append(np.array(p[0], np.float64))
    return out


@functools.lru_cache(maxsize=2)
def rn_lakeview():
    """Lakeview Drive East, Bryson City -> tunnel, stitched from the USGS road pieces (west of -83.477)."""
    with open(os.path.join(MAPDIR, "rn", "lakeview.geojson")) as f:
        fc = json.load(f)
    segs = []
    for ft in fc["features"]:
        if ft["properties"]["name"] != "Lakeview Drive East":
            continue
        segs.append(np.array(ft["geometry"]["coordinates"], np.float64))
    start = np.array(COORDS["lv_start"])
    k = min(range(len(segs)), key=lambda i: min(np.hypot(*(segs[i][0] - start)), np.hypot(*(segs[i][-1] - start))))
    cur = segs.pop(k)
    if np.hypot(*(cur[-1] - start)) < np.hypot(*(cur[0] - start)):
        cur = cur[::-1]
    out = [cur]
    while segs:
        end = out[-1][-1]
        best, bi, rev = 1e9, -1, False
        for i, sg in enumerate(segs):
            for r, p in ((False, sg[0]), (True, sg[-1])):
                d = math.hypot(*(p - end))
                if d < best:
                    best, bi, rev = d, i, r
        if best > 0.002:
            break
        sg = segs.pop(bi)
        out.append(sg[::-1] if rev else sg)
    pts = np.vstack(out)
    return np.vstack([pts, np.array([COORDS["tunnel"]])])


@functools.lru_cache(maxsize=4)
def state_outline(name, mapname):
    bm = basemap(mapname)
    with open(os.path.join(MAPDIR, "ne_10m_admin_1_states_provinces_lakes.geojson")) as f:
        states = json.load(f)
    for ft in states["features"]:
        if ft["properties"].get("name") == name and ft["properties"].get("adm0_a3") == "USA":
            g = ft["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            return [bm._poly_px(p[0]) for p in polys]
    return []


@functools.lru_cache(maxsize=16)
def road_chain(name, bbox=(-180, -90, 180, 90), level=None, src="roads_i80.geojson"):
    """Stitch the Natural Earth pieces of one highway into a single west-to-east lon/lat polyline inside bbox."""
    lon0, lat0, lon1, lat1 = bbox
    with open(os.path.join(MAPDIR, src)) as f:
        fc = json.load(f)
    segs = []
    for ft in fc["features"]:
        pr = ft["properties"]
        if pr["name"] != name or (level and pr["level"] != level):
            continue
        g = ft["geometry"]
        for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            a = np.array(ln, np.float64)
            inside = (a[:, 0] >= lon0) & (a[:, 0] <= lon1) & (a[:, 1] >= lat0) & (a[:, 1] <= lat1)
            if inside.any():
                segs.append(a)
    if not segs:
        return np.zeros((0, 2))
    k = min(range(len(segs)), key=lambda i: min(segs[i][0, 0], segs[i][-1, 0]))
    cur = segs.pop(k)
    if cur[-1, 0] < cur[0, 0]:
        cur = cur[::-1]
    out = [cur]
    while segs:
        end = out[-1][-1]
        best, bi, rev = 1e9, -1, False
        for i, sg in enumerate(segs):
            for r, p in ((False, sg[0]), (True, sg[-1])):
                d = math.hypot(*(p - end))
                if d < best:
                    best, bi, rev = d, i, r
        if best > 0.6:
            break
        sg = segs.pop(bi)
        out.append(sg[::-1] if rev else sg)
    pts = np.vstack(out)
    inside = (pts[:, 0] >= lon0) & (pts[:, 0] <= lon1) & (pts[:, 1] >= lat0) & (pts[:, 1] <= lat1)
    return pts[inside]


@functools.lru_cache(maxsize=4)
def kc_creek_ll(name="Kiowa Creek"):
    """Stitch the NHD pieces of one creek into a single south-to-north lon/lat polyline."""
    with open(os.path.join(MAPDIR, "kc", "creeks.geojson")) as f:
        fc = json.load(f)
    segs = []
    for ft in fc["features"]:
        if ft["properties"].get("GNIS_NAME") != name or not ft["geometry"]:
            continue
        g = ft["geometry"]
        for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            segs.append(np.array([p[:2] for p in ln], np.float64))
    k = min(range(len(segs)), key=lambda i: min(segs[i][0, 1], segs[i][-1, 1]))
    cur = segs.pop(k)
    if cur[-1, 1] < cur[0, 1]:
        cur = cur[::-1]
    out = [cur]
    while segs:
        end = out[-1][-1]
        best, bi, rev = 1e9, -1, False
        for i, sg in enumerate(segs):
            for r, q in ((False, sg[0]), (True, sg[-1])):
                d = math.hypot(*(q - end))
                if d < best:
                    best, bi, rev = d, i, r
        if best > 0.05:
            break
        sg = segs.pop(bi)
        out.append(sg[::-1] if rev else sg)
    pts = np.vstack(out)
    return tuple(map(tuple, pts[::2]))


def catmull(points, n=24):
    pts = np.array(points, np.float64)
    if len(pts) < 3:
        return pts
    P = np.vstack([pts[0], pts, pts[-1]])
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for t in np.linspace(0, 1, n, endpoint=False):
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(pts[-1])
    return np.array(out)


def partial(path, frac):
    if frac >= 1:
        return path
    seg = np.hypot(*np.diff(path, axis=0).T)
    cum = np.concatenate([[0], np.cumsum(seg)])
    L = cum[-1] * frac
    k = np.searchsorted(cum, L)
    if k <= 0:
        return path[:1]
    a = (L - cum[k - 1]) / max(seg[k - 1], 1e-6)
    return np.vstack([path[:k], path[k - 1] + (path[k] - path[k - 1]) * a])


class MapScene(Base):
    """cam: list of (time, lon, lat, zoom) keyframes (zoom 1 = 1 basemap px per screen px).
    layers: list of dicts {type: route|pin|label|state|rail|marker, ...} with appear times."""

    def __init__(self, mapname, cams, layers=(), title=None, grade_dark=1.0):
        self.mapname, self.cams, self.layers, self.title = mapname, cams, layers, title

    def _cam(self, t):
        cs = self.cams
        if t <= cs[0][0]:
            return cs[0][1:]
        for a, b in zip(cs, cs[1:]):
            if t <= b[0]:
                k = ease_io((t - a[0]) / max(b[0] - a[0], 1e-6))
                # zoom interpolated geometrically
                z = math.exp(lerp(math.log(a[3]), math.log(b[3]), k))
                return lerp(a[1], b[1], k), lerp(a[2], b[2], k), z
        return cs[-1][1:]

    def frame(self, t):
        bm = basemap(self.mapname)
        lon, lat, z = self._cam(t)
        cx, cy = bm.px(lon, lat)
        if self.mapname[:3] in ("aa_", "rn_", "rc_", "kc_", "kz_", "nt_", "rp_", "rr_", "pm_", "sg_", "cr_", "pa_", "ls_", "fp_", "ht_", "zw_", "wb_", "h8_", "h7_", "vc_", "eh_", "bt_"):  # keep the view inside the basemap
            bh, bw = bm.img.shape[:2]
            z = max(z, W / bw, H / bh)
            cx = min(max(cx, W / (2 * z)), bw - W / (2 * z))
            cy = min(max(cy, H / (2 * z)), bh - H / (2 * z))
        M = np.array([[z, 0, W / 2 - z * cx], [0, z, H / 2 - z * cy]], np.float32)
        out = cv2.warpAffine(bm.img, M, (W, H), flags=cv2.INTER_LINEAR if z >= 0.7 else cv2.INTER_AREA,
                             borderMode=cv2.BORDER_CONSTANT, borderValue=(14, 22, 32))

        def scr(pts):
            return np.stack([pts[:, 0] * z + M[0, 2], pts[:, 1] * z + M[1, 2]], 1)

        for L in self.layers:
            typ = L["type"]
            t0 = L.get("t0", 0.0)
            if t < t0 or (L.get("t1") is not None and t > L["t1"] + 0.4):
                continue
            fade = 1.0 if L.get("t1") is None else 1 - prog(t, L["t1"], 0.4)
            if typ == "state":
                arrs = state_outline(L["name"], self.mapname)
                a = ease_io(prog(t, t0, 0.6)) * fade
                layer = out.copy()
                for pts in arrs:
                    sp = np.round(scr(pts) * 4).astype(np.int32)
                    if L.get("fill"):
                        cv2.fillPoly(layer, [sp], L.get("fill"), cv2.LINE_AA, shift=2)
                for pts in arrs:
                    sp = np.round(scr(pts) * 4).astype(np.int32)
                    cv2.polylines(layer, [sp], True, L.get("color", YELLOW), L.get("width", 4), cv2.LINE_AA, shift=2)
                out = cv2.addWeighted(layer, a * L.get("alpha", 1.0), out, 1 - a * L.get("alpha", 1.0), 0)
            elif typ in ("route", "rail", "road"):
                if typ == "road":
                    ll = road_chain(L["name"], tuple(L.get("bbox", (-180, -90, 180, 90))), L.get("level"),
                                    L.get("src", "roads_cg.geojson" if self.mapname.startswith("cg_") else "roads_dp.geojson" if self.mapname.startswith("dp_") else "roads_rn.geojson" if self.mapname.startswith("rn_") else "roads_rc.geojson" if self.mapname.startswith("rc_") else "roads_kc.geojson" if self.mapname.startswith("kc_") else "roads_kz.geojson" if self.mapname.startswith("kz_") else "roads_nt.geojson" if self.mapname.startswith("nt_") else "roads_rp.geojson" if self.mapname.startswith("rp_") else "roads_rr.geojson" if self.mapname.startswith("rr_") else "roads_pm.geojson" if self.mapname.startswith("pm_") else "roads_sg.geojson" if self.mapname.startswith("sg_") else "roads_cr.geojson" if self.mapname.startswith("cr_") else "roads_pa.geojson" if self.mapname.startswith("pa_") else "roads_ls.geojson" if self.mapname.startswith("ls_") else "roads_fp.geojson" if self.mapname.startswith("fp_") else "roads_ht.geojson" if self.mapname.startswith("ht_") else "roads_zw.geojson" if self.mapname.startswith("zw_") else "roads_wb.geojson" if self.mapname.startswith("wb_") else "roads_h8.geojson" if self.mapname.startswith("h8_") else "roads_h7.geojson" if self.mapname.startswith("h7_") else "roads_vc.geojson" if self.mapname.startswith("vc_") else "roads_eh.geojson" if self.mapname.startswith("eh_") else "roads_bt.geojson" if self.mapname.startswith("bt_") else "roads_i80.geojson"))
                    if L.get("reverse"):
                        ll = ll[::-1]
                    path = np.array([bm.px(lon, lat) for lon, lat in ll])
                elif "ll" in L:
                    path = np.array([bm.px(lon, lat) for lon, lat in L["ll"]])
                else:
                    pts = np.array([bm.px(*COORDS[n]) if isinstance(n, str) else bm.px(*n) for n in L["path"]])
                    path = catmull(pts, 20) if L.get("smooth", True) else pts
                frac = ease_io(prog(t, t0, L.get("draw", 2.0)))
                part = scr(partial(path, frac))
                if len(part) >= 2:
                    col = L.get("color", YELLOW)
                    w = L.get("width", 6)
                    layer = out.copy()
                    if L.get("dash"):
                        seg = np.hypot(*np.diff(part, axis=0).T)
                        cum = np.concatenate([[0], np.cumsum(seg)])
                        on = (cum // L["dash"]) % 2 == 0
                        for k in range(len(part) - 1):
                            if on[k]:
                                p0, p1 = part[k], part[k + 1]
                                cv2.line(layer, (int(p0[0]), int(p0[1])), (int(p1[0]), int(p1[1])), col, w, cv2.LINE_AA)
                    else:
                        ip = np.round(part * 4).astype(np.int32)
                        cv2.polylines(layer, [ip], False, (0, 0, 0), w + 6, cv2.LINE_AA, shift=2)
                        cv2.polylines(layer, [ip], False, col, w, cv2.LINE_AA, shift=2)
                    if L.get("traffic"):
                        full = scr(path)
                        seg = np.hypot(*np.diff(full, axis=0).T)
                        cum = np.concatenate([[0], np.cumsum(seg)])
                        n = L["traffic"]
                        for j in range(n):
                            d = ((t - t0) * L.get("speed", 140) + j * cum[-1] / n) % cum[-1]
                            k = min(max(int(np.searchsorted(cum, d)), 1), len(full) - 1)
                            p = full[k - 1] + (full[k] - full[k - 1]) * (d - cum[k - 1]) / max(seg[k - 1], 1e-6)
                            cv2.circle(layer, (int(p[0]), int(p[1])), max(4, w), WHITE, -1, cv2.LINE_AA)
                    if typ == "rail":  # cross ties
                        seg = np.hypot(*np.diff(part, axis=0).T)
                        cum = np.concatenate([[0], np.cumsum(seg)])
                        step = 22
                        for d in np.arange(step, cum[-1], step):
                            k = np.searchsorted(cum, d)
                            if k <= 0 or k >= len(part):
                                continue
                            p = part[k - 1] + (part[k] - part[k - 1]) * (d - cum[k - 1]) / max(seg[k - 1], 1e-6)
                            v = part[k] - part[k - 1]
                            nrm = np.array([-v[1], v[0]]) / max(np.hypot(*v), 1e-6) * 9
                            a1, a2 = (p + nrm).astype(int), (p - nrm).astype(int)
                            cv2.line(layer, tuple(a1), tuple(a2), col, 3, cv2.LINE_AA)
                    head = part[-1]
                    if frac < 1:
                        cv2.circle(layer, (int(head[0]), int(head[1])), w + 5, WHITE, -1, cv2.LINE_AA)
                    out = cv2.addWeighted(layer, fade, out, 1 - fade, 0)
            elif typ == "band":  # wide translucent stroke, e.g. a mountain chain
                pts = np.array([bm.px(*COORDS[n]) if isinstance(n, str) else bm.px(*n) for n in L["path"]])
                path = catmull(pts, 20)
                frac = ease_io(prog(t, t0, L.get("draw", 1.5)))
                part = scr(partial(path, frac))
                if len(part) >= 2:
                    layer = out.copy()
                    cv2.polylines(layer, [np.round(part * 4).astype(np.int32)], False, L.get("color", YELLOW),
                                  int(L.get("width", 40) * z), cv2.LINE_AA, shift=2)
                    a = L.get("alpha", 0.35) * fade
                    out = cv2.addWeighted(layer, a, out, 1 - a, 0)
            elif typ == "poly":  # translucent filled area (e.g. a park)
                pts = scr(np.array([bm.px(*p) for p in L["pts"]]))
                a = ease_io(prog(t, t0, 0.6)) * fade
                layer = out.copy()
                ip = np.round(pts * 4).astype(np.int32)
                cv2.fillPoly(layer, [ip], L.get("fill", (70, 140, 80)), cv2.LINE_AA, shift=2)
                cv2.polylines(layer, [ip], True, L.get("color", (120, 200, 120)), L.get("width", 3), cv2.LINE_AA, shift=2)
                out = cv2.addWeighted(layer, a * L.get("alpha", 0.45), out, 1 - a * L.get("alpha", 0.45), 0)
            elif typ == "polys":  # several lon/lat polygons (lake flooding in, park area)
                a = ease_io(prog(t, t0, L.get("fadein", 0.6))) * fade * L.get("alpha", 0.45)
                if a > 0:
                    layer = out.copy()
                    for ll in L["polys"]:
                        ip = np.round(scr(np.array([bm.px(lon, lat) for lon, lat in ll])) * 4).astype(np.int32)
                        cv2.fillPoly(layer, [ip], L.get("fill", (70, 140, 80)), cv2.LINE_AA, shift=2)
                        if L.get("width", 3):
                            cv2.polylines(layer, [ip], True, L.get("color", (120, 200, 120)), L.get("width", 3), cv2.LINE_AA, shift=2)
                    out = cv2.addWeighted(layer, a, out, 1 - a, 0)
            elif typ == "cloud":  # storm cloud with rain streaks over a lon/lat point
                x, y = scr(np.array([bm.px(*COORDS[L["at"]]) if isinstance(L["at"], str) else bm.px(*L["at"])]))[0]
                a = ease_out(prog(t, t0, 0.5)) * fade
                sc = L.get("scale", 1.0)
                layer = out.copy()
                rng = np.random.default_rng(int(t * 24))
                for _ in range(70):
                    rx = x + rng.uniform(-150, 150) * sc
                    ry = y + rng.uniform(10, 190) * sc
                    cv2.line(layer, (int(rx), int(ry)), (int(rx - 10 * sc), int(ry + 34 * sc)), (150, 190, 230), 2, cv2.LINE_AA)
                for dx, dy, r in ((-90, 0, 70), (-20, -30, 90), (70, -10, 80), (130, 15, 55), (-150, 20, 50)):
                    cv2.circle(layer, (int(x + dx * sc), int(y + dy * sc)), int(r * sc), (70, 74, 84), -1, cv2.LINE_AA)
                for dx, dy, r in ((-80, -10, 60), (-15, -40, 78), (65, -20, 68)):
                    cv2.circle(layer, (int(x + dx * sc), int(y + dy * sc)), int(r * sc), (104, 108, 118), -1, cv2.LINE_AA)
                if L.get("bolt") and ((t - t0) * 1.3) % 1.0 < 0.08:
                    pts = np.array([[x, y + 30 * sc], [x - 20 * sc, y + 90 * sc], [x + 10 * sc, y + 100 * sc], [x - 15 * sc, y + 170 * sc]])
                    cv2.polylines(layer, [pts.astype(np.int32)], False, (255, 250, 210), 5, cv2.LINE_AA)
                out = cv2.addWeighted(layer, a, out, 1 - a, 0)
                if L.get("label"):
                    self._label(out, L["label"], x, y - 150 * sc, t, t0 + 0.2, "c", fade, L.get("size", 40), True)
            elif typ == "funnel":  # a tornado moving along a lon/lat path, with its swath
                pts = np.array([bm.px(*COORDS[n]) if isinstance(n, str) else bm.px(*n) for n in L["path"]])
                path = catmull(pts, 16)
                frac = ease_io(prog(t, t0, L.get("draw", 3.0)))
                part = scr(partial(path, frac))
                if len(part) >= 2:
                    layer = out.copy()
                    cv2.polylines(layer, [np.round(part * 4).astype(np.int32)], False, (150, 150, 160), int(L.get("swath", 50) * z),
                                  cv2.LINE_AA, shift=2)
                    out = cv2.addWeighted(layer, 0.28 * fade, out, 1 - 0.28 * fade, 0)
                    hx, hy = part[-1]
                    layer = out.copy()
                    for k in range(7):
                        rr = 16 + k * 9
                        ang = t * 9 + k * 0.9
                        cv2.ellipse(layer, (int(hx + 4 * math.sin(ang)), int(hy - k * 14)), (rr, max(4, rr // 3)), 0, 0, 360,
                                    (225, 225, 230), 3, cv2.LINE_AA)
                    out = cv2.addWeighted(layer, 0.9 * fade, out, 1 - 0.9 * fade, 0)
                    if L.get("label"):
                        self._label(out, L["label"], hx, hy - 150, t, t0 + 0.2, "c", fade, L.get("size", 40), True)
            elif typ == "hurricane":  # spinning hurricane symbol moving along a real lon/lat track, the track drawn behind it
                pts = np.array([bm.px(*COORDS[n]) if isinstance(n, str) else bm.px(*n) for n in L["path"]])
                path = catmull(pts, 12)
                frac = ease_io(prog(t, t0, L.get("draw", 3.0)))
                part = scr(partial(path, frac))
                col = L.get("color", (240, 96, 72))
                if len(part) >= 2:
                    layer = out.copy()
                    cv2.polylines(layer, [np.round(part * 4).astype(np.int32)], False, (0, 0, 0), L.get("width", 5) + 4, cv2.LINE_AA, shift=2)
                    cv2.polylines(layer, [np.round(part * 4).astype(np.int32)], False, col, L.get("width", 5), cv2.LINE_AA, shift=2)
                    out = cv2.addWeighted(layer, 0.9 * fade, out, 1 - 0.9 * fade, 0)
                    hx, hy = part[-1]
                    s = L.get("size", 50)
                    ang = -(t - t0) * L.get("spin", 3.5)
                    layer = out.copy()
                    for arm in (0.0, math.pi):
                        arc = np.array([(hx + math.cos(ang + arm + k * 0.17) * (s * 0.32 + k * s * 0.045),
                                         hy + math.sin(ang + arm + k * 0.17) * (s * 0.32 + k * s * 0.045)) for k in range(22)])
                        cv2.polylines(layer, [np.round(arc * 4).astype(np.int32)], False, (0, 0, 0), int(s * 0.2) + 4, cv2.LINE_AA, shift=2)
                        cv2.polylines(layer, [np.round(arc * 4).astype(np.int32)], False, (238, 238, 244), int(s * 0.2), cv2.LINE_AA, shift=2)
                    cv2.circle(layer, (int(hx), int(hy)), int(s * 0.34), (0, 0, 0), int(s * 0.16) + 4, cv2.LINE_AA)
                    cv2.circle(layer, (int(hx), int(hy)), int(s * 0.34), col, int(s * 0.16), cv2.LINE_AA)
                    out = cv2.addWeighted(layer, fade, out, 1 - fade, 0)
                    if L.get("label"):
                        self._label(out, L["label"], hx, hy - s * 1.7, t, t0 + 0.2, "c", fade, L.get("lsize", 40), True)
            elif typ == "sun":
                x, y = scr(np.array([bm.px(*COORDS[L["at"]]) if isinstance(L["at"], str) else bm.px(*L["at"])]))[0]
                a = ease_out(prog(t, t0, 0.5)) * fade
                layer = out.copy()
                r = L.get("r", 46)
                cv2.circle(layer, (int(x), int(y)), r, (250, 214, 90), -1, cv2.LINE_AA)
                for k in range(10):
                    ang = k * math.pi / 5 + t * 0.4
                    p0 = (int(x + math.cos(ang) * r * 1.35), int(y + math.sin(ang) * r * 1.35))
                    p1 = (int(x + math.cos(ang) * r * 1.85), int(y + math.sin(ang) * r * 1.85))
                    cv2.line(layer, p0, p1, (250, 214, 90), 5, cv2.LINE_AA)
                out = cv2.addWeighted(layer, a, out, 1 - a, 0)
                if L.get("label"):
                    self._label(out, L["label"], x, y + r * 2.6, t, t0 + 0.2, "c", fade, L.get("size", 40), True)
            elif typ == "pin":
                x, y = scr(np.array([bm.px(*COORDS[L["at"]]) if isinstance(L["at"], str) else bm.px(*L["at"])]))[0]
                k = ease_out(prog(t, t0, 0.35))
                col = L.get("color", YELLOW)
                r = L.get("r", 11)
                if L.get("pulse", True):
                    ph = ((t - t0) * 1.2) % 1.0
                    rr = int(r + 40 * ph)
                    layer = out.copy()
                    cv2.circle(layer, (int(x), int(y)), rr, col, 3, cv2.LINE_AA)
                    out = cv2.addWeighted(layer, (1 - ph) * k * fade, out, 1 - (1 - ph) * k * fade, 0)
                cv2.circle(out, (int(x), int(y)), int(r * k) + 4, (0, 0, 0), -1, cv2.LINE_AA)
                cv2.circle(out, (int(x), int(y)), int(r * k), col, -1, cv2.LINE_AA)
                if L.get("label"):
                    self._label(out, L["label"], x, y, t, t0 + 0.15, L.get("side", "r"), fade, L.get("size", 40),
                                L.get("box", False))
            elif typ == "label":
                x, y = scr(np.array([bm.px(*COORDS[L["at"]]) if isinstance(L["at"], str) else bm.px(*L["at"])]))[0]
                self._label(out, L["text"], x + L.get("dx", 0), y + L.get("dy", 0), t, t0, L.get("side", "c"), fade,
                            L.get("size", 40), L.get("box", False), L.get("color", WHITE))
            elif typ in ("gate", "xmark"):
                x, y = scr(np.array([bm.px(*COORDS[L["at"]]) if isinstance(L["at"], str) else bm.px(*L["at"])]))[0]
                k = ease_back(prog(t, t0, 0.35)) * fade
                if k > 0:
                    s = L.get("size", 34) * k
                    if typ == "xmark":
                        for sg in (1, -1):
                            cv2.line(out, (int(x - s), int(y - s * sg)), (int(x + s), int(y + s * sg)), (0, 0, 0), 16, cv2.LINE_AA)
                            cv2.line(out, (int(x - s), int(y - s * sg)), (int(x + s), int(y + s * sg)), RED, 10, cv2.LINE_AA)
                    else:
                        cv2.rectangle(out, (int(x - s * 1.6), int(y - s * 0.35)), (int(x + s * 1.6), int(y + s * 0.35)), (0, 0, 0), -1)
                        for q in range(4):
                            xa = x - s * 1.5 + q * s * 0.75
                            cv2.rectangle(out, (int(xa), int(y - s * 0.25)), (int(xa + s * 0.75), int(y + s * 0.25)),
                                          RED if q % 2 == 0 else WHITE, -1)
                        cv2.line(out, (int(x - s * 1.6), int(y)), (int(x - s * 1.6), int(y + s * 1.2)), WHITE, 5, cv2.LINE_AA)
                    if L.get("label"):
                        self._label(out, L["label"], x, y + (s + 30 if L.get("side") == "b" else 0), t, t0 + 0.15,
                                    L.get("side", "r"), fade, L.get("size_txt", 40), L.get("box", False))
            elif typ == "marker":  # tunnel marker: small yellow rectangle arch
                x, y = scr(np.array([bm.px(*COORDS[L["at"]])]))[0]
                k = ease_out(prog(t, t0, 0.3))
                if k > 0:
                    s = 19 * k
                    col = L.get("color", YELLOW)
                    cv2.rectangle(out, (int(x - s), int(y - s)), (int(x + s), int(y + s)), (0, 0, 0), -1)
                    cv2.rectangle(out, (int(x - s + 3), int(y - s + 3)), (int(x + s - 3), int(y + s - 3)), col, -1)
                    if L.get("num"):
                        n = text_sprite(str(L["num"]), "bebas", 38, BLACK, False)
                        over(out, n, x - n.w / 2, y - n.h / 2 + 2, k)
        if self.title:
            a = 1 - prog(t, self.dur - 0.3, 0.3)
            tt = text_sprite(self.title, "bebas", 46, WHITE, True, tracking=3)
            over(out, tt, 70 - 24, H - 130, a * ease_out(prog(t, 0.2, 0.4)))
            cv2.rectangle(out, (70, H - 58), (70 + int((tt.w - 48) * ease_out(prog(t, 0.2, 0.6))), H - 52), YELLOW, -1)
        return out

    def _label(self, out, text, x, y, t, t0, side, fade, size=40, box=False, color=WHITE):
        k = ease_out(prog(t, t0, 0.35)) * fade
        if k <= 0:
            return
        if box:
            sp = text_sprite(text, "bebas", size, BLACK, False, tracking=1)
            bx = rounded_rect_sprite(sp.w - 30, sp.h - 40, YELLOW, 4, 255)
        else:
            sp = text_sprite(text, "bebas", size, color, True, tracking=1)
            bx = None
        if side == "r":
            px, py = x + 22, y - sp.h / 2
        elif side == "l":
            px, py = x - sp.w + 2, y - sp.h / 2
        elif side == "t":
            px, py = x - sp.w / 2, y - sp.h + 6
        elif side == "b":
            px, py = x - sp.w / 2, y - 4
        else:
            px, py = x - sp.w / 2, y - sp.h / 2
        if bx is not None:
            over(out, bx, px + 15, py + 20, k)
        over(out, sp, px, py, k)


@functools.lru_cache(maxsize=8)
def rn_flow(names, start, stop_lon=None, tol=0.004, offset_lat=0.0):
    """Stitch NHD flowline pieces (any of `names`) into one lon/lat path starting nearest `start`, optionally stopping
    once the path goes west of stop_lon. Used for the old river bed under Fontana Lake and for Hazel Creek."""
    with open(os.path.join(MAPDIR, "rn", "rivers.geojson")) as f:
        fc = json.load(f)
    segs = []
    for ft in fc["features"]:
        if ft["properties"]["GNIS_NAME"] not in names:
            continue
        g = ft["geometry"]
        for ln in (g["coordinates"] if g["type"] == "MultiLineString" else [g["coordinates"]]):
            segs.append(np.array(ln, np.float64)[:, :2])
    st = np.array(start, np.float64)
    k = min(range(len(segs)), key=lambda i: min(np.hypot(*(segs[i][0] - st)), np.hypot(*(segs[i][-1] - st))))
    cur = segs.pop(k)
    if np.hypot(*(cur[-1] - st)) < np.hypot(*(cur[0] - st)):
        cur = cur[::-1]
    out = [cur]
    while segs:
        end = out[-1][-1]
        best, bi, rev = 1e9, -1, False
        for i, sg in enumerate(segs):
            for r, p in ((False, sg[0]), (True, sg[-1])):
                d = math.hypot(*(p - end))
                if d < best:
                    best, bi, rev = d, i, r
        if best > tol:
            break
        sg = segs.pop(bi)
        out.append(sg[::-1] if rev else sg)
    pts = np.vstack(out)
    if stop_lon is not None:
        idx = np.where(pts[:, 0] < stop_lon)[0]
        if len(idx):
            pts = pts[:idx[0] + 1]
    pts = pts.copy()
    pts[:, 1] += offset_lat
    return pts


@functools.lru_cache(maxsize=2)
def rn_old_road():
    """Approximate line of the old NC 288: the Tuckasegee from Bryson City (NHD), then the centre line of the flooded
    Little Tennessee channel (from the NHD lake polygon) west to the mouth of Hazel Creek, nudged to the north bank."""
    east = rn_flow(("Tuckasegee River",), COORDS["bryson"], None, 0.01)
    bm = basemap("rn_lake")
    mask = np.zeros(bm.img.shape[:2], np.uint8)
    for ll in rn_lake_lonlat():
        cv2.fillPoly(mask, [np.round(np.array([bm.px(*p) for p in ll]) * 4).astype(np.int32)], 1, cv2.LINE_8, shift=2)
    pts = []
    lat_prev = float(east[-1][1])
    lon0 = float(east[-1][0])
    for lon in np.arange(lon0 - 0.004, -83.722, -0.004):
        x, _ = bm.px(lon, 35.45)
        col = mask[:, int(x)]
        ys = np.where(col > 0)[0]
        if not len(ys):
            continue
        runs = np.split(ys, np.where(np.diff(ys) > 1)[0] + 1)
        cands = []
        for rr in runs:
            yc = rr.mean()
            # invert px -> lat on the Mercator basemap
            n = 256 * 2 ** bm.z
            yy = (yc + bm.oy) / n
            lat = math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * yy))))
            cands.append((abs(lat - lat_prev) - 0.0005 * len(rr), lat))
        lat = min(cands)[1]
        if abs(lat - lat_prev) > 0.012:
            lat = lat_prev
        pts.append((lon, lat))
        lat_prev = lat
    west = np.array(pts)
    k = np.ones(5) / 5
    west[:, 1] = np.convolve(np.pad(west[:, 1], 2, mode="edge"), k, mode="valid")
    path = np.vstack([east, west, [COORDS["hazel_mouth"]]])
    path[:, 1] += 0.0015
    return path


@functools.lru_cache(maxsize=2)
def rc_viaduct():
    """The C&O riverfront line along the James at the foot of Church Hill (USGS railroads), west to east."""
    with open(os.path.join(MAPDIR, "rc", "r_38.geojson")) as f:
        fc = json.load(f)
    segs = []
    for i in (17, 57, 87, 0, 99, 66, 125):
        g = fc["features"][i]["geometry"]
        a = np.array(g["coordinates"] if g["type"] == "LineString" else g["coordinates"][0], np.float64)[:, :2]
        if segs and np.hypot(*(a[-1] - segs[-1][-1])) < np.hypot(*(a[0] - segs[-1][-1])):
            a = a[::-1]
        elif not segs and a[0, 0] > a[-1, 0]:
            a = a[::-1]
        segs.append(a)
    pts = np.vstack(segs)
    return pts[pts[:, 0] < -77.402]


@functools.lru_cache(maxsize=4)
def rp_data(name):
    """Rollins Pass line data: rp_grade.json (old grade over the pass, USGS roads) and rp_routes.json (USGS rail lines)."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name)) as f:
        return json.load(f)


def rp_ll(key):
    if key in ("full", "west", "east", "gap"):
        return [tuple(p) for p in rp_data("rp_grade.json")[key]]
    return [tuple(p) for p in rp_data("rp_routes.json")[key]]


@functools.lru_cache(maxsize=2)
def rr_data():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rr_route.json")) as f:
        return json.load(f)


def rr_ll(key):
    return [tuple(p) for p in rr_data()[key]]


def pm_data():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "pm_route.json")) as f:
        return json.load(f)


def pm_ll(key):
    return [tuple(p) for p in pm_data()[key]]


def cr_data():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cr_route.json")) as f:
        return json.load(f)


def cr_ll(key):
    return [tuple(p) for p in cr_data()[key]]


def sg_data():
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sg_route.json")) as f:
        return json.load(f)


def sg_ll(key):
    return [tuple(p) for p in sg_data()[key]]
