# Nest boxes and UConn's WiFi

Only 5 of the lab's 109 current nest boxes are within 150 m of one of UConn's outdoor WiFi access points, and 51 are not on UConn's map at all. These files show how we know. What it means for the cameras is in [UConn's network](../docs/uconn-network.md#which-boxes-are-near-an-outdoor-access-point).

| File | What is in it |
| --- | --- |
| [nest_boxes_vs_its_map.csv](nest_boxes_vs_its_map.csv) | All 129 boxes in Storrs on the lab's map, with their positions. 109 are current and 20 were removed. The same as on the map on December 25, 2026 |
| [its_black_symbols.csv](its_black_symbols.csv) | The 24 outdoor access points drawn on the 2024 map from UConn's IT department (ITS) |
| [coverage_by_box.csv](coverage_by_box.csv) | The distance from each current box to the two nearest access points |
| [coverage_check.py](coverage_check.py) | Computes the distances and checks them a second way: `python3 -I coverage_check.py` |

- **The bands A to D only say where to measure first.** They do not predict a signal.
- **Box numbers were reused.** All 13 boxes added in 2025 have the number of a removed box, so name a box by its number and year.
- **Accuracy:** 5 to 10 m. The positions of the access points were read from the ITS map by matching its symbols to the lab's boxes. ITS confirmed on November 3, 2026 that they are outdoor access points. Indoor ones are not on the map.
