# Fly detection with yolo

In no particular order, the following need to be installed if using a mac:

- Latest version of python
- Homebrew
- Ffmpeg

In the cluster, make sure you have a conda environment that activates upon login and has a direct path to python and ultralytics software.

Create the following files:

The .yaml file outlines the location of the training files and validation files with a full path. It also says how many objects are being detected (nc: #) and what those objects are defined as (names: - XXX)

**detectionModel_2.yaml**

```yaml
train: /home/FCAM/[username removed]/videoDetection/detectionModel_2/train
val: /home/FCAM/[username removed]/videoDetection/detectionModel_2/val
nc: 1
names:
 - fly
```

The .py file will run the actual code to train the object detection model. This needs to be a separate python file because the commands use python code.

**yoloModelTrain.py**

```python
from ultralytics import YOLO

model=YOLO("/home/FCAM/[username removed]/videoDetection/detectionModel_2/yolo26x.pt")

results=model.train(data="/home/FCAM/[username removed]/videoDetection/detectionModel_2/detectionModel_2.yaml", epochs=100)
```

The shell file is necessary so that you can run the training as a batch script using the HPC. After laying out the $SBATCH conditions, it will call on the python training code

**modelTrainingBatchScript.sh**

```bash
#! /bin/bash
#SBATCH --job-name=yolo_model_training
#SBATCH --cpus-per-task=1
#SBATCH --mem=50G
#SBATCH --mail-type=ALL
#SBATCH --qos=general
#SBATCH --mail-user=[email removed]
#SBATCH --output=%x_%j.out
#SBATCH --error=%x_%j.err

python3 "/home/FCAM/[username removed]/videoDetection/detectionModel_2/yoloModelTrain.py"
```
