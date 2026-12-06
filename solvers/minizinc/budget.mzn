% Budget split across campaigns - declarative twin of ../budget_ortools.py.
% Everything is integer cents, and the CPA itself is kept in cents: instead
% of rounding 10000/cpa_cents into a per-$100 conversion count, each campaign
% gets weight[i] = lcm_cents div cpa_cents[i]. lcm_cents is a common multiple
% of every CPA, so every weight is an EXACT integer and
%   score = sum(alloc[i] * weight[i])
%         = lcm_cents * sum(alloc[i] / cpa_cents[i])
% i.e. the LP objective scaled without any rounding. The assertion below
% fails loudly if the data ever drifts from that invariant.

int: NC;
array[1..NC] of string: names;
array[1..NC] of int: min_cents;
array[1..NC] of int: max_cents;
array[1..NC] of int: cpa_cents;
array[1..NC] of int: weight;      % exact: weight[i] * cpa_cents[i] = lcm_cents
int: lcm_cents;
int: budget_cents;

set of int: CAMPAIGNS = 1..NC;
array[CAMPAIGNS] of var 0..budget_cents: alloc;

constraint forall(i in CAMPAIGNS)(cpa_cents[i] > 0);
constraint forall(i in CAMPAIGNS)(weight[i] * cpa_cents[i] == lcm_cents);
constraint forall(i in CAMPAIGNS)(alloc[i] >= min_cents[i]);
constraint forall(i in CAMPAIGNS)(alloc[i] <= max_cents[i]);
constraint sum(i in CAMPAIGNS)(alloc[i]) == budget_cents;

var int: score = sum(i in CAMPAIGNS)(alloc[i] * weight[i]);
solve maximize score;

output ["ALLOCATION (MiniZinc, budget = " ++ show(budget_cents div 100) ++ " USD)\n"] ++
       [names[i] ++ ": " ++ show(alloc[i] div 100)
        ++ "." ++ show((alloc[i] mod 100) div 10) ++ show(alloc[i] mod 10)
        ++ " USD\n" | i in CAMPAIGNS] ++
       ["OBJECTIVE: " ++ show(score)
        ++ " (conversions scaled by lcm_cents = " ++ show(lcm_cents)
        ++ ", exact - no CPA rounding)\n"];
