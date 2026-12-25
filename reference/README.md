# Files from the lab

Sila I.'s own files, shared with the team in fall 2026. They are kept as received, apart from what was taken out for privacy: passwords, email addresses, private links, a username, and three sections of the outline. What the code really does is in the [review](../docs/sila-code-review.md).

| File | What it is |
| --- | --- |
| [Project_Outline.md](Project_Outline.md) | **The two goals of the project,** and the problems to solve |
| [Inanoglu_RPI_Programming.md](Inanoglu_RPI_Programming.md) | How the lab sets up a camera |
| [Inanoglu_YOLO_Object_Detection.md](Inanoglu_YOLO_Object_Detection.md) | How the lab trains its fly detection model |
| [recordingScript.py](recordingScript.py) | Records video in files of 1 hour |
| [autorecord.service.py](autorecord.service.py) | Starts the recording at power on. It is a systemd service, not Python, in spite of its name |
| [stop.service](stop.service), [stop.timer](stop.timer) | Stop the recording at 20:30 |
| [restart.service](restart.service), [restart.timer](restart.timer) | Restart the Pi at 05:00 |

The guide mentions two documents that anybody can read online: the [PICT camera guide](https://doi.org/10.1111/2041-210X.13618) and SUSE's [guide to systemd timers](https://documentation.suse.com/smart/systems-management/html/systemd-working-with-timers/index.html).
