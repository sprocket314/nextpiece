---
title: "One good turn: introducing Hitomagari"
date: 2026-12-30T16:28:30Z
draft: false
summary: "Hitomagari is my new logic puzzle, free to play in your browser or on your phone, with no adverts. It has one rule: draw a single closed loop that turns exactly once in every coloured region. Here is how it came about, and how to solve one step by step."

designers: ["Carlos Moreno Serrano", "Swaroop Guggilam"]
puzzle_types: ["logic"]
tags: ["loop puzzles", "web games", "puzzle design"]
series: []
featureimage: "cover.jpg"
featureimagecaption: "A solved 7 × 7 Hitomagari: one closed loop, one turn in every region"
showTableOfContents: true
instagram: true
instagram_image: "instagram.jpg"
instagram_caption: |-
  Hitomagari, my new logic puzzle, is live. One rule: draw a single closed loop that turns exactly once in every coloured region.

  1,320 puzzles in four sizes and three levels: solve five to unlock the next step. Plus a daily puzzle for everyone.

  Play in your browser or on your phone, even offline. Free, with no adverts: hitomagari.nextpiece.co.uk

  Read how to solve one, step by step, on nextpiece.co.uk (link in bio).

  #logicpuzzle #looppuzzle #dailypuzzle #puzzledesign #puzzlegame
---

Hitomagari is my new puzzle, and for once there is nothing to print. It is a logic puzzle, it is free with no adverts, and you can play it in your browser or on your phone right now: [hitomagari.nextpiece.co.uk](https://hitomagari.nextpiece.co.uk/).

It has one rule: **draw one closed loop that turns exactly once in every coloured region.** The name says the same thing: *hitomagari* (ひと曲がり) is Japanese for "one bend".

## How it came about

I wanted to design a new type of logic puzzle, like the ones in Nikoli's magazines, or like Sudoku. My inspiration was [Unruly](https://www.chiark.greenend.org.uk/~sgtatham/puzzles/js/unruly.html), where you fill a grid with black and white squares. I didn't want to make a variant of it. I wanted to show that very few rules are enough to open up a huge space of puzzles, all of them solvable by pure logic, without trial and error.

As with my other designs, I worked on it with Claude. I gave it the brief, it proposed the rules, and I played the results. The first one, Two's Company, was a number puzzle where a cell showing a 3 has exactly three matching neighbours. It worked, but it was not fun, so it had to go: that is [the question I always come back to](/posts/humble-beginnings/). Two other ideas never got as far as a playable version. One had rules that were too loose, and the other turned out to be mathematically impossible.

Then came the loop. The first version was called One Good Turn: you marked the corners and the loop drew itself. I couldn't trace the rope myself, and the interface was not intuitive. Now you simply drag to draw it, and that is when I fell in love with it.

What I really love about Hitomagari is how logical it is. You can always fully deduce the solution if you follow the logical rules, like with Sudoku and Unruly. Its simplicity is also captivating. You may be able to wing it on the lower levels, but you will need full brain power for the harder ones. And I have code that can make even bigger grids, if we ever need them.

## How it works

- The loop runs through the middle of the cells, across or up and down. It never crosses or touches itself.
- Every region gets exactly one corner. The loop can also go straight through a region, as often as it likes.
- The loop doesn't have to visit every cell.

The regions are the only clue. There are no numbers and no symbols in the grid, but every puzzle has exactly one solution and you never have to guess.

## One turn deserves another

So how can you solve a puzzle with no numbers in it? The trick is that corners come in pairs.

Every straight run of the loop has a corner at each end. So if you look along any row and count the corners, they pair up: the first joins the second, the third joins the fourth. The same happens in every column. That gives you the one fact to remember:

**Every row and every column holds an even number of corners: 0, 2, 4 and so on.**

One corner on its own in a row is impossible. Put that together with "one corner in every region" and you can start solving.

## A puzzle solved step by step

This is puzzle 5-1-1, a Gentle 5 × 5 and the very first one on the site. You may want to [try it yourself first](https://hitomagari.nextpiece.co.uk/#5-1-1).

![Puzzle 5-1-1, a 5 by 5 grid with six coloured regions. Row by row: four yellow cells and a blue one; three orange and two blue; two green, one orange, one purple and one pink; two green and three pink; three green and two pink.](puzzle.png "Six regions, so we are looking for six corners")

In the pictures below, a ring is a corner and a dot is a cell that can't be one. Whatever is new in each step is in red, and so are the rows or columns we are counting.

{{< disassembly >}}
step-1.png | **Purple** has a single cell, so its corner has to go there.
step-2.png | **Yellow** lies entirely in the top row, so its corner is somewhere in that row. One corner there is odd, so there must be a second. The only other region that reaches the top row is **blue**, with one cell. That is blue's corner, and the other two blue cells get a dot.
step-3.png | In the second row, blue is ruled out and only **orange** is left. A corner there would be on its own, so orange can't turn in this row. It has one other cell, just below, and its corner goes there.
step-4.png | The last column already has blue's corner, which needs a partner. Only **pink** can give it one. We don't know which of the three pink cells it is yet, but it has to be in this column, so the rest of pink gets a dot.
step-5.png | The fourth column has purple's corner, and everything below it now has a dot. The partner has to be above, in **yellow**.
step-6.png | In the first column, only **green** is left. One corner on its own is odd, so green can't turn there. The second column is the same. That leaves a single green cell, in the bottom row.
step-7.png | Only **pink** is missing, with three cells to choose from. The third row already has two corners, and a third would be odd. The fourth row has none, and one would be odd. So it is the bottom row, where it pairs up with green.
step-8.png | All six corners are in place. Join them in pairs along each row and column, and the loop draws itself: one loop, one turn in every region.
{{< /disassembly >}}

Every step used one of two facts: each region has one corner, and each row and column has an even number of them. Those two are enough to solve every Gentle puzzle, whatever its size.

## When it gets harder

Steady and Tricky puzzles need a few more ideas:

- **Count several rows at once.** If every row is even, so is any group of rows together. If three regions lie entirely inside the top two rows, a fourth corner has to join them there. The same goes for columns.
- **Watch where two ends meet.** If the loop enters a cell from the side and also from above, it can't cross itself, so that cell is a corner.
- **Don't close the loop too soon.** A turn that shuts the loop while a region still has no corner is wrong.

## What you will find on the site

- **1,320 puzzles**, 110 for each combination of four sizes (5 × 5 to 8 × 8) and three levels (Gentle, Steady and Tricky).
- **Something to unlock.** You start at puzzle 5-1-1, and solving a puzzle unlocks the next one. Solve five 5 × 5 Gentle and the 5 × 5 Steady ones open too, five of those open the Tricky ones, then come the 6 × 6 Gentle, and so on up to the 8 × 8 Tricky.
- **A daily puzzle**, open to everyone, from a 6 × 6 Gentle on Mondays to an 8 × 8 Tricky on Sundays.
- **Hints that teach.** The first press tells you where to look, for free. The second gives you the reason and the answer, and costs you a point.
- **A leaderboard.** The harder the puzzle, the more points you get. Pick a nickname and you are in: no email, no password.
- **Offline play.** Install it on your phone or computer from the browser and it works without a connection. Your points are sent when you are back online.
- **One score on all your devices.** Start on your computer, scan a QR code, and carry on from your phone.

The game has a version number. When I add new puzzles it will go up, and [What's new](https://hitomagari.nextpiece.co.uk/#news) will tell you what has changed.

Every puzzle has a number, so you can keep track of the ones you have solved and moan about a specific one.

## Its relatives

I looked for a puzzle with this exact rule and didn't find one. The closest are [Regional Loop](https://www.logic-puzzles.ropeko.ch/php/db/puzzle.php?id=302), from the 2017 World Puzzle Championship, and Swaroop Guggilam's [Regional Masyu](https://www.gmpuzzles.com/blog/2014/08/masyu-regional-swaroop-guggilam/). Both also count turns by region, but both put circles in the grid as well. There is also [Detour](https://cross-plus-a.com/html/cros7detr.htm), where numbers tell you how many times the loop turns in a region, and the loop has to visit every cell. If you know of an earlier puzzle with the same rule, please tell me in the comments.

Now go and [play](https://hitomagari.nextpiece.co.uk/), and let me know in the comments which number beats you!
