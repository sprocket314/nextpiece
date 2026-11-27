---
title: "Tools of the trade"
date: 2026-11-27T10:58:00Z
draft: false
summary: "My next two designs were tools for designing puzzles: Qubits, for prototyping TICs, and Boxy, which turns Qubits into packing puzzles, plus the Minima puzzles that inspired it."

designers: ["Carlos Moreno Serrano", "Andrew Crowell", "Frédéric Boucher", "Samuel Cook", "Volker Latussek", "Lucie Pauwels", "László Molnár"]
puzzle_types: ["TIC", "packing"]
tags: ["puzzle design", "3D printing", "MakerWorld", "prototyping"]
series: ["My designs"]
series_order: 3
series_label: "April – May 2026"
featureimage: "cover.jpg"
featureimagecaption: "Two Boxy boxes built from panels and connectors, with qubit pieces inside"
showTableOfContents: true
instagram: true
instagram_caption: ""
---

After [Going public](/posts/going-public/), my next two designs were not puzzles but tools for
making them: Qubits, a kit for prototyping TICs (Turning Interlocking Cubes), and Boxy, which turns
Qubits into packing puzzles. Both are free to print on
[my MakerWorld profile](https://makerworld.com/en/@sprocket314).

I absolutely adore TICs: they are so elegant and fun to play with. However, they are very hard to design due to the rotations involved. I know that software is rapidly evolving thanks to the advent of AI, and even without AI, Andrew Crowell managed to write code that simulates the rotations and can find TICs programmatically, which is an insane achievement. For us mortals, the only way to design a TIC was to physically try different ideas with Livecubes. The problem with Livecubes is that they are hard to get. As I have a 3D printer, I decided to create my own version of Livecubes from scratch. I opened Fusion 360 and started various prototypes. That led to the creation of the Qubits.

## Qubits

*April 2026 · [free on MakerWorld](https://makerworld.com/en/models/2674781-qubits-build-your-own-tic-prototype)*

Let me start by explaining what a TIC is: it is a cube formed by interlocking pieces, mostly made of voxels (little cubes), but the twist is that these pieces cannot interlock into a cube without involving one or more rotations. Regular orthogonal moves are not sufficient. So you have to find angles where the pieces can slot into place thanks to the chamfer of the edges and corners. That little bit of extra clearance is what allows for rotations.

![Qubits snapped together into puzzle pieces: a black piece in front, white, yellow, brown and pink ones behind](qubits.jpg "Qubits")

Qubits are reusable little cubes that snap together into the big pieces of a TIC (basically those voxels we talked about), so you don't
have to waste a ton of plastic on failed models. I recommend printing them in different colours to make it easier to distinguish each TIC piece.

They come in three fits. Use the looser one for rapid prototyping, when you have to change the
shape of each piece many times. Once you settle on the shape of a piece, use the loose or tight
qubits to make it almost solid: they sometimes need some encouragement with a hammer, and then
they stay connected very solidly, like gluing the pieces together without glue. The tight version
is very tight on purpose, so you can fix a particular piece semi-permanently, and it will probably need hammering. To begin with, I recommend loose or looser: most people prefer the looser version; I prefer the loose one. It's a matter of choice.

There are two shapes: the basic qubit and the end qubit. You only ever need one end qubit for each
big piece, so a 4×4×4 TIC made of four big pieces takes 60 basic qubits and 4 end qubits.

The first layer of a print always gets squished a little to stick to the plate, which makes the
nubs on that face a bit weaker. With the looser qubits, avoid joining two of them on that face if
you can, or use a tighter qubit for that joint.

There are also two types of qubit, one with rounded corners and edges and one with straight sharp edges. I would recommend printing the rounded type to provide that extra clearance. I would remove the print profile for the straight-edge version, but some people might like it for other projects.

## Boxy

*May 2026 · [free on MakerWorld](https://makerworld.com/en/models/2833927-boxy-design-your-own-packing-puzzles)*

Boxy is a reusable modular system that, combined with Qubits, can create endless restricted packing
puzzles. You choose which panels and connectors to print, and make as many copies as you need.
Qubits become the pieces of your puzzle, and you modify them as you need. The obstacle panels have
qubit-compatible indentations, so you can click qubits in place as obstacles. No supports needed,
and there is also a heavier lattice version of the full set.

{{< photos cols="2" >}}
boxy-built.jpg     | Two boxes built from panels and white connectors, with qubit pieces inside
boxy-set.jpg       | Panels and connectors
boxy-lattice.jpg   | Lattice panels
boxy-obstacles.jpg | Obstacle panels: qubits click into the indentations
{{< /photos >}}

For the obstacle panels, I would suggest using a tighter version of Qubits so they become semi-permanent while you manipulate or design the shape of your playing pieces. The main inspiration for Boxy was the famous Minima series from Frédéric Boucher. I love his Minima puzzles, I have almost the entire series, and I wanted to try my hand at designing my very own.

Like me, many other designers have been inspired by this series. Below you can see some of the original Minima puzzles and some of the more recent designs inspired by it.

I hope that you get inspired by this blog post and bring a new Minima puzzle to the world.

### Frédéric Boucher's Minima

{{< photos >}}
minima-bauhaus.jpg | [Minima Bauhaus](https://puzz.buzz/puzzles/8321-minima-bauhaus) · photo: Alfonso89
minima-xiii.jpg    | [Minima XIII](https://puzz.buzz/puzzles/8093-minima-xiii) · photo: chrisrasko
minima-twins.jpg   | [Minima Twins](https://puzz.buzz/puzzles/8899-minima-twins) · photo: Alfonso89
minima-egg.jpg     | [Minima Egg](https://puzz.buzz/puzzles/8900-minima-egg) · photo: Alfonso89
minima-domino.jpg  | [Minima Domino](https://puzz.buzz/puzzles/4774-minima-domino) · photo: Alfonso89
minima-ludique.jpg | [Minima Ludique](https://puzz.buzz/puzzles/5391-minima-ludique) · photo: Alfonso89
{{< /photos >}}

### Minima by other designers

One of the newest is Minima C by my friend Samuel Cook, just released by Brian Menold at
[Wood Wonders](https://woodwondersonline.com/collections/new-puzzles/products/minima-c).

{{< photos >}}
minima-c.jpg           | [Minima C](https://woodwondersonline.com/collections/new-puzzles/products/minima-c) by Samuel Cook · photo: Brian Menold, Wood Wonders
minima-ronde.jpg       | [Minima Ronde](https://puzz.buzz/puzzles/10832-minima-ronde) by Dr. Volker Latussek · photo: Alfonso89
minima-flop.jpg        | [Minima Flop](https://puzz.buzz/puzzles/5392-minima-flop) by Dr. Volker Latussek · photo: Alfonso89
minima-nest.jpg        | [Minima Nest](https://puzz.buzz/puzzles/5390-minima-nest) by Lucie Pauwels · photo: Alfonso89
minima-fibonacci-1.jpg | [Minima Fibonacci 1](https://puzz.buzz/puzzles/5393-minima-fibonacci-1) by László Molnár · photo: Alfonso89
minima-fibonacci-2.jpg | [Minima Fibonacci 2](https://puzz.buzz/puzzles/5394-minima-fibonacci-2) by László Molnár · photo: Alfonso89
{{< /photos >}}

Photos from [PuzzBuzz](https://puzz.buzz/); each caption credits the PuzzBuzz
member who shared it. Minima C photo by Brian Menold of
[Wood Wonders](https://woodwondersonline.com/).
