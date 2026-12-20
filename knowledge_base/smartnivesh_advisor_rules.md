# How the SmartNivesh Advisor Works

The SmartNivesh financial advisor is rule-based. It is not a machine learning model, so every suggestion can be traced back to a simple rule. It reads your recorded income and expenses and uses your age and risk profile.

Rule 1, emergency fund: the target is six months of your average monthly expenses. If your average monthly expense is Rs 20,000, the emergency fund target is Rs 1,20,000.

Rule 2, equity percentage: the starting point is 100 minus your age. A 25 year old starts at 75% equity. The risk profile then adjusts it: LOW subtracts 10 points, MEDIUM changes nothing and HIGH adds 10 points. The result is kept between 20% and 80%.

Rule 3, the rest of the money: the remaining percentage after equity is split 60% to debt, 25% to gold and 15% to cash.

Monthly surplus is your average monthly income minus your average monthly expenses. The suggested amounts are the allocation percentages applied to this surplus. If your expenses are equal to or higher than your income, the surplus is zero and there is nothing to allocate yet.

The calculators in SmartNivesh use standard compound interest. The lump sum calculator uses FV = P x (1 + r)^n. The SIP calculator assumes the investment is made at the start of every month. The dashboard shows profit or loss as current value minus amount invested. CAGR is the compound annual growth rate and is only shown for investments older than about three months.
