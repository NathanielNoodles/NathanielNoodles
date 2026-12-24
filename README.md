<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/banner.png"><img src="assets/banner.webp" width="100%" alt="Nathaniel Gaines, next to a field of digits that settles into a glowing map of launch windows to Mars"></picture>

I'm a software engineering student at Washington State University, graduating in May 2028. I work at WSU's Crimson Service Desk, and last summer I was an intern at Fast Enterprises, working in C# and SQL Server. I'm looking for a Summer 2027 internship, and I'd love for it to involve things that leave the atmosphere.

[Website](https://nathanielnoodles.github.io) · [Resume](https://nathanielnoodles.github.io/resume.pdf) · [LinkedIn](https://www.linkedin.com/in/nathaniel-gaines-750332367) · [nathaniel@cavebear42.com](mailto:nathaniel@cavebear42.com)

<details>
<summary>What are the numbers up there?</summary>
<br>

Every digit is a trip to Mars. Left to right is the day you launch, bottom to top is how long you fly, and the digit is the extra speed you need in km/s (dim ones are 10 or more, so you only see the last digit). The bright patch is the late 2028 launch window.

It starts as noise because nothing is solved yet. For each trip, the code looks for the one orbit that leaves Earth on that day and meets Mars on time, by cutting the range of possible answers in half over and over. That's called Lambert's problem, and each frame is one more cut.

</details>

## [OrbitBook](https://github.com/omaradil28/NO)

**Java, Spring Boot, H2.** A team project. The code lives in a teammate's repo.

Rideshare launches sell space by the kilogram, so we built the booking desk: quotes, deposits, delays, refunds. There were three of us, and I led the team. I wrote the pricing, booking and cancellation rules, and the tests for them.

This is my cancellation rule. The numbers are how much of what you've paid you lose, and the dot is you, waiting too long to cancel. (You never get the 20% deposit back, unless the launch slips by more than two weeks.)

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/refund-dark.svg"><img src="assets/refund-light.svg" width="640" alt="Cancellation fee by days before launch: 10% at 180 or more, 30% from 90, 60% from 30, and 90% in the last month"></picture>

<details>
<summary>What I found when I load tested it</summary>
<br>

Nothing failed, but one number looked off. Half the requests finished in about 10 ms, while the slowest 5% took over 220 ms. The likely reason is the bookings page: it lists every booking ever made, so it got heavier the longer the test ran. By the end the test had pulled down 983 MB. Showing the list in pages should fix it. We didn't make that change, so it's written up as a known bug.

</details>

## [Argus-G2](https://github.com/NathanielNoodles/argus-glasses)

**TypeScript, Python.** The glasses app is public. The server on my PC is private.

An app for my Even Realities G2 smart glasses. It shows what's due and what's next, and if I press once and talk, my PC types it. I built it with Claude Code. This is the simulator running on example data.

<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/argus.png"><img src="assets/argus.webp" width="420" alt="The glasses display: talk now, typing, done"></picture>

## Before you go, water my tulip

<!-- plant:start -->
<p align="center">
<a href="https://github.com/NathanielNoodles/NathanielNoodles/issues/new?title=water+the+plant&body=Just+press+the+green+button.+The+tulip+does+the+rest."><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/plant/thirsty.png"><img src="assets/plant/thirsty.webp" width="216" alt="A potted tulip. Click to water it."></picture></a><br>
<a href="https://github.com/NathanielNoodles/NathanielNoodles/issues/new?title=water+the+plant&body=Just+press+the+green+button.+The+tulip+does+the+rest."><b>Water it</b></a><br>
<a href="https://github.com/NathanielNoodles">NathanielNoodles</a> watered it last, but that was a while ago. It's getting thirsty. Watered once so far.<br>
<sub>Opens a GitHub issue. Submit it and the plant updates in about a minute.</sub>
</p>
<!-- plant:end -->

<picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/row.png"><img src="assets/row.webp" width="100%" alt="Eight plants swaying in the grass as a cursor brushes past them"></picture>

<sub>Plants drawn by DeskPlant, a little Windows toy I made with Claude. I made this page with Claude Code too.</sub>
