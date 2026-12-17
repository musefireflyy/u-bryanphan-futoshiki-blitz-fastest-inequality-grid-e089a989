# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun competition](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/musefireflyy/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/musefireflyy/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty "Futoshiki Blitz: Fastest Inequality Grid Solver".

`main.py` reads a batch of Futoshiki puzzles (T puzzles; each `N K`, an N×N
grid with 0 for empty cells, then K inequalities `r1 c1 r2 c2` meaning the
first cell is smaller) and writes the solved grids. It keeps each cell's
candidate values as a bitmask and propagates with a work queue: a singleton
leaves its row and column, each inequality trims the other cell's bound, and
hidden singles in rows/columns are assigned to a fixed point. Search branches
on the cell with the fewest candidates (MRV), copying the masks.
