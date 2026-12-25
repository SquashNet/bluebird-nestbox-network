**Project outline and goals:**

The first goal of this project is to establish a camera system in the Connecticut nest boxes to remotely monitor the nest boxes and record continuous footage for behavioral analysis. The second goal is to create an object detection model that can detect when flies enter the nest so that video footage can be filtered out for analysis. 

Currently, I can record continuous footage with my camera set up, but it is labor intensive to switch out the batteries and I find that it glitches quite a bit. Meanwhile, the object detection model has too many false positives and is quite slow. I would love to:

- Reduce the power consumption of the RPI camera. It would be amazing if it could run as long as possible with less frequent battery changes. Currently, it will run on the solar panel for 2-3 days.

- One solution is to have the camera shut off when it is night time. I have done this with a system timer, but it has to be connected to WiFi to work. An alternative is to code the camera so that it is photosensitive and shuts off or turns on based on light.

- [https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4](https://www.hackster.io/reichley/solar-powered-squirrel-kam-pi-zero-w-updated-797db4) could this be feasible?

- Increase WiFi coverage to the boxes so that the cameras can connect when deployed. I have no idea if this is possible, but if they are connected to WiFi then maybe they can be remotely accessed from the lab?

- Improve the accuracy and efficiency of the object detection model. Less than 5% of footage that is collected will actually contain flies that I will then systematically analyze. Having an object detection model will dramatically reduce manual processing of the videos.

- I have been using YOLO, but we can use other model detection programs

- [https://motioneyeos.org/](https://motioneyeos.org/) 

**Relevant and helpful links: **

Inanoglu_RPI_Programming [private link removed]

- Includes how I go about setting up the raspberry pi camera and some of the code that I wrote to make the autorecord script and system timers.

Nest Box Locations [private link removed]

- This google map has the box locations for both Hartford and Storrs, but we will just be focusing on Storrs. The boxes span as far as the Depot campus, Spring Valley student farm, Horsebarn Hill, and Farrell Fields in downtown.

[Solar power bank that powers the cameras](https://www.amazon.com/dp/B0F4DLKXJB?lv=shuf&channelId=500&plpRedirect=mhFallback&th=1)

- In the field it will power a camera for 2-3 days, 3 days was achieved when the camera shut off at night and there was a lot of sunlight

[Three sections for the team removed]

Last edit 30-Sep-2026

Sila Inanoglu ([personal email removed])