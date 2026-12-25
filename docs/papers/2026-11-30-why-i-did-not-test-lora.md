# Why I Did Not Test LoRa: Limits and Best Uses

Nov 30, 2026 · Koray Kavgaci

## Introduction

I did not test LoRa for the nest box cameras, and I do not think it can be the way we get video out of the boxes. This paper explains both points. The reason is arithmetic, not a lack of effort. If the camera encoder hits its target of 1 megabit per second (not yet measured), one camera records about 7 GB a day. The fastest LoRa uplink available in the United States moves 12,500 bits per second. Even if I sent only the clips that contain flies, about 350 MB a day, one camera would need about 62 hours of nonstop transmitting to move one day of clips. That is the best case rate, before any overhead.

That does not make LoRa useless. It is built for short status messages from battery powered sensors, and parts of this project need exactly that: knowing which boxes are alive, which batteries died, and which memory cards are full. My claim is narrow. LoRa is not viable as the video link. It is a reasonable candidate for a status link.

The paper has five parts. First, what the network has to carry. Second, what LoRa and LoRaWAN are. Third, the data rate math and the network rules that rule out video. Fourth, why I did not run a LoRa test and what I did instead. Fifth, what LoRa could be used for in this project.

## What the network has to carry

Dr. Sarah Knutie's lab studies nest parasites of eastern bluebirds and uses more than 100 nest boxes at UConn each year, with small cameras in the box roofs. Sila Inanoglu of the lab set two goals: keep the cameras recording continuous footage that can be monitored remotely, and build a model that finds flies in that footage so the lab can filter it. The lab needs 50 cameras deployed by April 20, 2027, at sites in Storrs: the Depot campus, Spring Valley student farm, Horsebarn Hill, and Farrell Fields. Fifteen cameras are on hand now.

Each camera is a Raspberry Pi Zero 2 W with a Camera Module 3 NoIR Wide, running from a solar power bank that lasts about 3 days. The Pi's WiFi works only on 2.4 GHz, and the board has no battery backed clock. The current recording script saves 640 by 480 video, encoded at a target of 1,000,000 bits per second, in one hour files.

That target sets the data volume. I have not measured real file sizes, so the figures below assume the encoder meets its target.

| What is sent | One camera | 50 cameras |
| --- | --- | --- |
| One hour of video | 450 MB | 22.5 GB |
| One recording day (05:00 to 20:30, 15.5 hours) | about 7 GB | about 350 GB |
| One day of fly footage only (under 5% of the video) | about 350 MB | about 17.4 GB |

My part of the project is the network. ITS told me that most box locations do not have usable WiFi coverage, and that outdoor access points cost over $2,000 each plus cabling, with a 90 day purchase lead time. Dr. Wang replied to ITS on October 22 that outdoor WiFi is not planned, and that the boxes outside WiFi coverage could use inexpensive cellular hotspots or LoRaWAN. That is how LoRa became a candidate, and it is the question this paper answers.

## What LoRa and LoRaWAN are

LoRa and LoRaWAN are two layers of one system. LoRa is the radio signal itself, a way of modulating a signal so it travels far on very little power. LoRaWAN is the network protocol on top, which defines how devices, gateways, and servers exchange messages.

A LoRaWAN network has four parts. A node, which is the sensor with a LoRa radio, sends a short message. Any gateway in range picks it up and forwards it over the internet to a network server, such as The Things Network (TTN) or a ChirpStack server. The network server hands the data to an application. So the gateway needs its own internet connection, by Ethernet, WiFi, or cellular. In the United States the radios use the 902 to 928 MHz band, called US915. TTN's US915 page lists 72 uplink channels: 64 at 125 kHz and 8 at 500 kHz.

Two traits matter for this project. The first is range and power. LoRa is built for long range and years of life on a small battery, and Seeed's page for the Wio-E5 mini lists a sleep current as low as 2.1 microamps for the module in one low power mode. The second is a very low data rate. Arduino's support page lists high bandwidth applications as a poor fit, because the maximum data rate is 27 kbit/s and the network duty cycle limits it further. Messages are short. In the US plan the application payload runs from 11 bytes at the slowest data rate to 222 bytes at the fastest.

The basic device type, Class A, sends whenever it has something to say and listens for a reply only in short windows right after it sends (ST Community post quoting the specification). That shapes what a LoRa link can be used for, which I cover in the last section.

## Why LoRa cannot carry the video

A LoRa test measures whether a signal gets from a box to a gateway. It cannot make that signal carry more data than the radio allows. The data rate sets the answer before any test is run.

TTN's US915 table lists the uplink bit rates. The 64 channels at 125 kHz run from 980 bit/s (data rate 0) to 5,470 bit/s (data rate 3). The 8 channels at 500 kHz run at 12,500 bit/s (data rate 4). The table below shows how long one camera would have to transmit nonstop to send each amount of data at those rates. These are raw bit rates, so real times are longer. LoRaWAN adds at least 13 bytes of overhead to every message, and lost messages have to be sent again.

| Data to send | Size | At 12,500 bit/s (best case) | At 5,470 bit/s | At 980 bit/s (slowest) | Time the camera took to record it |
| --- | --- | --- | --- | --- | --- |
| One hour of video | 450 MB | 80 hours | 7.6 days | 42.5 days | 1 hour |
| One day of fly footage only | 350 MB | 62 hours | 5.9 days | 33 days | 24 hours |
| One full recording day | about 7 GB | 52 days | 119 days | 661 days | 24 hours |

Every row is impossible. One hour of video takes at least 80 hours to send, and the camera makes a new hour of video every hour, so the backlog only grows. Even one day of fly footage alone takes 62 hours at the best case rate, which is 2.6 times longer than the day it came from, and the camera would hold the channel the whole time.

Gateway capacity gives the same answer from the other side. One channel at 12,500 bit/s moves at most 135 MB a day (computed: 12,500 bits times 86,400 seconds, divided by 8). A gateway listens on eight channels, which is the number TTN's own fair use calculation assumes, so the ceiling is about 1.1 GB a day for everything the gateway hears. Fifty cameras sending only their fly footage would produce about 17.4 GB a day, about 16 times that ceiling. This is a generous ceiling. It assumes every channel runs at the 500 kHz rate, and it ignores overhead and collisions between cameras.

Could harder compression close the gap? Cutting the video size by 100 times would turn a day of fly footage into about 3.5 MB, or about 37 minutes of airtime per camera at the best rate. That moves the problem from impossible to very tight, but it costs picture quality. In the sample clip I checked, the fly is roughly 20 pixels across at 640 by 480 (my estimate from one frame), so heavy compression risks removing the thing the lab is looking for.

### Network rules that limit it further

The data rate is the hard limit. Three rules sit on top of it, and they show what LoRaWAN is meant to carry.

1. **Message size.** In the US plan the application payload is 11 bytes at the slowest data rate and 222 bytes at the fastest (TTN). At 222 bytes per message, one camera's fly footage for one day (350 MB) is about 1.58 million messages (computed, ignoring overhead). On the 125 kHz channels a message may stay on the air for at most 400 ms, a dwell time limit set by US radio rules. TTN's page also says the US plan has no duty cycle limit, which is why my argument rests on the data rate and not on a legal cap.
2. **TTN's fair use policy.** TTN's free community network limits each device to an average of 30 seconds of uplink airtime and 10 downlink messages per day. At 12,500 bit/s, 30 seconds is about 47 KB (computed: 46,875 bytes), before overhead. At that allowance, one hour of video would take about 9,600 days, or 26 years. One day of fly footage would take about 7,500 days, or 20 years. TTN's own advice is to keep payloads under 12 bytes and wait several minutes between messages. This policy applies only to the public network, and a 2017 comment on the same page says it was not being enforced then. So I treat it as a statement of what the network is for, not as my main argument. A private network with our own gateway and a ChirpStack server would not have this cap. It would still have the radio limits in the previous section.
3. **Downlinks.** A Class A device hears from the network only in short windows after it sends. On the public network that is at most 10 downlinks a day, so even commands sent to a box are rationed.

## Why I did not test it

I had five reasons. The first is the main one, and the others are practical.

1. **A test could not change the conclusion.** A LoRa test measures signal strength and whether messages arrive. The limit on video is the data rate, as shown above. A strong signal at every box would still leave a day of fly footage needing 62 hours of airtime.
2. **I had no LoRa hardware, and no gateway to talk to.** My test equipment was 3 Raspberry Pi Zero 2 W boards, 3 power banks, and 1 camera. A real LoRaWAN test needs a gateway on a building with an internet connection, plus radios for the nodes. I searched for a public gateway near the boxes (searches on TTN Mapper, UConn, and Storrs) and found no evidence of one. That is not proof that none exists, because I could not read the coverage map through search.
3. **The gateway would need UConn's cooperation.** ITS already told me that outdoor access points have a 90 day purchase lead time and that it judged WiFi expansion not feasible in our timeline. UConn's Network Access Policy requires ITS to approve new wireless access points on the university network.
4. **The cost does not fit the budget.** The working budget for anything installed in every box is about $10 per box. The Wio-E5 mini radio board I looked at was $21.90 as of October 22 (not rechecked), so radios alone for 50 boxes would be about $1,095 (computed), more than double the $500 total that the budget allows. The wake up module the team is considering already costs $22.40 per box. A gateway adds about $99 to $139 (the sources I found conflict).
5. **My time went to the route that can carry video.** About one month of project time was left on October 21, and the deployment deadline is April 20, 2027. My main research question is at Science 1, where two of three outside boxes connect to WiFi and one does not. I want to know whether a connecting box can act as a hotspot for the other. WiFi can move video. The PICT guide, written for an older Pi Zero W, reports a WiFi transfer rate of about 2 MB per second. At that speed a 450 MB hour of video takes about 4 minutes, about 1,280 times faster than the best LoRa rate (computed: 16,000,000 divided by 12,500). I have not measured the Zero 2 W myself.

One gap in this account: I do not have a record of Dr. Wang or the team deciding whether to test LoRa this semester. He suggested LoRaWAN as an option on October 22, and my notes list the question as open.

### What I did instead

I put my time into the WiFi route, because it is the only option I have found that can carry the video. The tests below are the ones I wrote and prepared. As of October 29 they had been checked only with stand in commands on a workspace, not on a Pi.

| Test | Question it answers |
| --- | --- |
| Upload speed on UCONN-GUEST with 1, then 2, then 3 Pis at once | How fast does one camera upload, and how does the speed split when cameras share one access point? |
| Quick speed check on one Pi | What are the latency, download speed, and upload speed on the network the Pi is on? |
| Signal at different spots through a relay (one Pi runs a relay network, two others measure) | Which spots near the boxes hear the relay, with no internet needed? |
| One radio relay (one Pi shares an uplink with nearby cameras) | Can one Pi carry traffic for cameras that have weak signal? |
| Camera file size at 2 and 30 frames per second | What is the real number of MB per hour, to replace my assumed 450 MB? |
| Power bank runtime and auto off | How long does a bank last, and does it stay on when the Pi is off, which decides whether a night shutoff module can wake the Pi? |

These tests answer the questions that decide the design. They show how fast a Pi really uploads on UCONN-GUEST, whether a relay Pi can carry video for cameras with weak signal, and whether the file size assumption behind every number in this paper is right. Until they are run, the figures here are calculations from specifications, not measurements.

## What LoRa could be used for

LoRa fits what the lab needs to know about the boxes, not what the boxes record. Sila's outline says the cameras glitch often, and with 50 cameras on batteries that last about 3 days, the lab would swap about 17 batteries a day (computed: 50 divided by 3). A status link would say which boxes are actually down, so a visit is not a guess.

| Use | What it would send | Limit |
| --- | --- | --- |
| Heartbeat | A few bytes saying the box is on and when it last recorded | Needs a gateway within range of the box |
| Health report | Free card space, an undervoltage flag, temperature. It fits in 11 bytes, the smallest US payload. | Battery level only if the power bank can report it to the Pi, which I do not know |
| Daily fly counts | The number of fly events seen that day | Needs a detector that runs on the Pi. Sila says the current model is slow and has many false positives |
| Commands to the box | Reboot, stop recording, open the hotspot for a pickup | The box hears a reply only after it sends. On the public network the cap is 10 per day |
| Time check | The network's time, which LoRaWAN 1.0.3 added as a request the device can make | Accuracy is stated as within 100 ms. It depends on the network server supporting it, and I have not confirmed that TTN or the Wio-E5 firmware does |

Time sync is the weakest of these. The team's plan already puts a DS3231 clock in each box, which drifts about 1 minute a year (computed from its datasheet figure of 2 ppm). A network time request would only be a cross check. The first four uses are the real case for LoRa.

**Data and power.** One 11 byte message an hour is about 264 bytes a day per box (computed), which is nothing next to 350 MB of video. Seeed lists a sleep current as low as 2.1 microamps for the Wio-E5 module in one low power mode, against the Pi's idle draw of about 100 to 120 mA (two measurements that conflict). I expect the radio to add little, but I have not measured the mini board's idle or transmit current.

**What would have to be true.** Three things. The boxes must be within range of a gateway, which only a range test can show. The gateway needs a building, a network connection, and ITS approval. And the radio must fit the budget. Only 5 current boxes are within about 150 m of a symbol on ITS's map (the symbols are probably access points, but ITS has not confirmed), so most boxes would need LoRa or nothing for status. At $21.90 each, 50 radio boards cost about $1,095 (computed). The $10 per box figure was an inferred working number, not a budget; there is a parts budget of unknown size, and a part can be bought if it is absolutely necessary, as of Dec 2.

## Conclusion

LoRa is not a viable way to get video out of the nest boxes. The best US uplink rate is 12,500 bit/s, and even one day of fly footage from one camera would need about 62 hours of nonstop transmitting. A gateway hears only about 1.1 GB a day at best, against about 17.4 GB a day for 50 cameras sending fly footage alone. No range test could change that, so I did not run one.

For the boxes outside WiFi coverage, the video options in my notes are collecting the files on a visit, a cellular pocket router, and sending less data by filtering on the Pi. A GL.iNet Puli router costs $129, and an AT&T 15 GB plan at $35 a month covers about 6 weeks of one camera's fly footage (computed: 15 GB divided by 350 MB a day). I have not tested any of these.

LoRa is still worth considering as a status link, because heartbeats and health reports need a few bytes and no video. The cheapest way to find out whether it works at the boxes is a range test with two Wio-E5 mini boards, about $43.80 at the prices I saw on October 22, with no gateway needed. I would ask Dr. Wang first whether his lab already has LoRa gear, and I would run the test only if the team wants a status link. The cost per box is the main obstacle, since one radio board costs more than twice the $10 per box budget.

This paper has limits. Every data volume figure assumes the encoder meets its target of 1 megabit per second, which I have not measured. I did not test LoRa, so I make no claim about its range at the box sites. The time and rate figures are calculations from published specifications, before overhead, so real transfers would be slower.

## Sources

Web pages (opened November 30, 2026, unless noted):

- The Things Network, US902 to 928 MHz band: channels, bit rates, payload sizes, dwell time, no duty cycle limit.
- The Things Network forum, Fair Use Policy explained: 30 seconds of uplink airtime and 10 downlinks per day, 13 bytes of overhead, private networks exempt.
- Seeed Studio, Wio-E5 mini: radio specifications, sleep current, USB interface.
- LoRa Alliance, What is LoRaWAN: LoRa as the physical layer and LoRaWAN as the network protocol.
- Arduino Help Center, About LoRa and LoRaWAN: suitable and unsuitable uses, 27 kbit/s maximum.
- ST Community, network time request in LoRaWAN: the DeviceTimeReq command, its accuracy, and Class A delivery.
- RobotShop, SenseCAP M2 gateway US915: $139, out of stock, Ethernet and Wi-Fi backhaul.
- Hackster store listing, SenseCAP M2 gateway US915: $99, network connection variants. The two prices conflict.
- Droissart et al., PICT practical guide v1.0.0: about 2 MB per second over WiFi on a Pi Zero W (page 33 of the copy in our project files). This version is outdated; the authors list a newer one.
- UConn Network Access Policy and DS3231 datasheet: taken from my course profile, not reopened for this paper.

Project documents (no web link):

- Sila Inanoglu, project outline (last edited September 30, 2026), and her recording script.
- UConn ITS, email of October 21, 2026, and Dr. Bing Wang's reply to ITS of October 22, 2026.
- My course profile and parts list, including the prices I recorded on October 22, 2026, which I have not rechecked.
