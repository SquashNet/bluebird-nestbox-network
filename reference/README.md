# Files from the lab

Sila I.'s own files, shared with the team in fall 2026. How the lab's cameras work today, and what their code really does, is in the [review](../docs/sila-code-review.md).

| File | What it is |
| --- | --- |
| [Project_Outline.md](Project_Outline.md) | **The two goals of the project,** and the problems to solve |
| [Inanoglu_RPI_Programming.md](Inanoglu_RPI_Programming.md) | How the lab sets up a camera |
| [Inanoglu_YOLO_Object_Detection.md](Inanoglu_YOLO_Object_Detection.md) | How the lab trains its fly detection model |
| [recordingScript.py](recordingScript.py) | Records video in files of 1 hour |
| [autorecord.service.py](autorecord.service.py) | Starts the recording at power on. It is a systemd service, not Python, in spite of its name |
| [stop.service](stop.service), [stop.timer](stop.timer) | Stop the recording at 20:30 |
| [restart.service](restart.service), [restart.timer](restart.timer) | Restart the Pi at 05:00 |

The words and the code are the lab's own. The pictures are left out, and so is what is private: passwords, email addresses, private links, a username, and three sections of the outline. Notes in square brackets are ours.
