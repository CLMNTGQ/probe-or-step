"""Exact idealized two-support limit. No sampled data."""
from fractions import Fraction as F

a,b,c = F(1,10),F(1,2),F(2,5)
# Integrate the uniform benefit over its two regions below and above the price cap.
context = ((c**3-a**3)/(6*c)+(b**2-c**2)/2-c*(b-c)/2)/(b-a)
fixed = ((a+b)/2)**2/(2*c)
assert context-fixed == F(1,64)
print(context, fixed, context-fixed)
